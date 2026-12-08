"""Trap audit for the math bank (meeting 2026-12-07, task 5: "review the traps before launch").

A trap is a wrong option plus the name the student reads under it after picking it (`Item.reasons`,
shown by web/assets/question.js optionLines and the verdict line "you <reason>"). This reads every
math template's generated items, as a student receives them, and counts four kinds of problem:

  wrong labels   L_generic  a wrong option with no name, the filler name or a generic one
                 L_dup      two wrong options in one item carry the same name
                 L_number   the name quotes a number found nowhere on the page (stem, table, figure, options);
                            mostly an intermediate step the name spells out, so read it, do not count it
                 L_drift    the name's own pattern in this template (the option is key x r, key + d, or a
                            number printed in the stem, in at least 75% of its draws) breaks on this draw
                 L_frame    the name does not start with a verb, so "that's what you get if you <name>" misreads
  giveaways      G_dup      two options print the same or are the same value
                 G_eqkey    a wrong option has the key's value printed another way
                 G_shape    the key is the only option of its printed shape (item.hands_the_key_over, the
                            gate's own rule, so 0 is expected)
                 G_odd      the key is the odd one out on one feature: three options share it and the key
                            does not, or the key has it and no other option does (feature in the detail)
                 G_hub      numeric options: the key is the one option the others are simple transforms of
                            (x2, /2, x3, x10, sign, reciprocal, square), so "pick the centre" finds it
                 G_ap       numeric options evenly spaced with the key in the middle two
                 G_outlier  numeric options: the key sits 3 spreads or more away from the other three
                 G_mid      numeric options: the key is the midpoint of two other options (key - d, key + d)
                 G_long     prose options: the key is the longest by 15% or more
                 These six are signals: each also fires on wrong options, so the table gives how often the
                 signal fired, how often it landed on the key against chance, and the templates where it
                 lands on the key at twice chance or more (G_ap 90%) on a quarter of their draws or more.
  implausible    P_neg      a negative wrong option where the question asks for a length, count, price,
                            time or other measure and the name does not mention a sign or an order
                 P_prob     a probability question with a wrong option above 1 or below 0
                 P_pct      "what percent of the" question with a wrong option above 100 or below 0
                 P_mag      a wrong option 100 times the key or more (or a hundredth or less) and the name
                            says nothing about units, powers, percent or place value
                 P_count    "how many" with a whole-number key and a wrong option that is not whole
                 P_angle    a triangle angle question with a wrong option at 180 degrees or more, or 0 or less
  key spread     the key letter per template; templates with one letter on 70% of draws or more

Not covered: whether a name describes the mistake that really gives its value. That needs the
mathematics; the 2026-12-07 review did it by hand on one draw of every MCQ template.

Rates are per 1,000 multiple-choice draws (an item counts once per class). Grid-in items have no
printed traps; their named wrong values (`spr_mistakes`) get the label checks only.

  PYTHONPATH=. .venv/bin/python tools/trap_audit_math.py [--topic SLUG] [--template NAME]
        [--seeds 40] [--worst 25] [--examples 3] [--spread] [--json OUT]

Read only: it generates items and prints counts. It changes no template.
"""

from __future__ import annotations

import argparse
import collections
import json
import math
import re
import sys

from satbank.item import UNIT_SUFFIX, hands_the_key_over
from satbank.registry import generate, templates, topic_of

LETTERS = "ABCD"
FILLER = "near-miss arithmetic slip"
MINUS = "−"

CLASSES = {
    "label": ("L_generic", "L_dup", "L_number", "L_drift", "L_frame"),
    "giveaway": ("G_dup", "G_eqkey", "G_shape", "G_odd", "G_hub", "G_ap", "G_outlier", "G_mid", "G_long"),
    "implausible": ("P_neg", "P_prob", "P_pct", "P_mag", "P_count", "P_angle"),
}
ALL = tuple(c for cs in CLASSES.values() for c in cs)
# what ranks a template as "worst": the classes that are defects rather than style
SEVERE = ("L_generic", "L_drift", "G_dup", "G_eqkey", "G_shape", "G_odd", "G_hub", "G_ap", "G_outlier", "G_mid",
          "G_long", "P_neg", "P_prob", "P_pct", "P_mag", "P_count", "P_angle")
# A signal points at one option (G_ap at the middle two). Chance is how often it would land on the key if
# the key's place among the options were random; a template gives the key away when the signal lands on
# the key at twice chance or more (AP: 90%), on at least a quarter of its draws.
SIGNALS = {"G_odd": 0.25, "G_hub": 0.25, "G_ap": 0.5, "G_outlier": 0.25, "G_mid": 0.25, "G_long": 0.25}

GENERIC = re.compile(r"^(?:(?:a |an )?(?:calculation|arithmetic|computation(?:al)?|careless|random|sign|"
                     r"algebra(?:ic)?|other|common)\s+(?:error|mistake|slip)|incorrect|wrong(?: answer)?|"
                     r"error|mistake|distractor|guess(?:ed)?|not the answer|trap)\.?$", re.I)
# first words that are past-tense verbs without -ed, or adverbs a past verb follows
VERBISH = set("""read gave took found left kept did put set made saw chose wrote split lost forgot thought ran
went got held let mistook misread misunderstood overlooked cut hit spread drew fit bought sold brought meant
built began began stuck threw knew told said took undid withdrew rewrote mistook understood overthought
never only also just first correctly incorrectly mistakenly still simply wrongly again then gave""".split())
EXPLAINS_SIGN = re.compile(r"sign|negativ|subtract|order|minus|revers|swap|backward|opposite|differen|"
                           r"below|left of|direction|decreas|drop|loss|flip", re.I)
EXPLAINS_SIZE = re.compile(r"unit|convert|percent|%|100|1,?000|squar|cub|power|exponent|minute|hour|second|"
                           r"scale|decimal|place|per |thousand|million|cent|²|³|factor|times|multipl|divid|"
                           r"inver|recipro|upside|root|area|volume|ratio|rate|growth|compound|year", re.I)
MEASURE = re.compile(r"\b(length|area|volume|perimeter|circumference|radius|diameter|distance|height|width|"
                     r"depth|how many|how much|cost|price|minutes|hours|seconds|days|weeks|speed|mass|weight|"
                     r"age|population|surface area|side length|number of (?!solutions|real|distinct|"
                     r"points|x-intercepts|times)|total|degrees|perimeter|in dollars|in feet|in meters)\b", re.I)
SIGNED_Q = re.compile(r"\b(value of|slope|change|difference|coordinate|intercept|minimum|maximum|rate of "
                      r"change|net|temperature|profit|balance|elevation|solution|root|zero|constant|"
                      r"coefficient|k\b|b\b|c\b|a\b|x\b|y\b|z\b)", re.I)
HEDGE = re.compile(r"\b(may|might|could|some|likely|possibl|suggest|probably|appears?)\b", re.I)
ABSOLUTE = re.compile(r"\b(all|always|every|must|proves?|definitely|certainly|none|never|cannot|caused?|"
                      r"entire|any)\b", re.I)
NEGATION = re.compile(r"\b(not|no|never|cannot|neither|nor)\b|n't", re.I)
CONSTANTS = {0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 15, 16, 20, 24, 25, 30, 36, 45, 50, 60, 90, 100, 120, 180,
             270, 360, 1000, 3.14, 0.5, 1.5, 2.5, 0.25, 0.75, 0.1, 0.01, 1000000, 1e9}
NUM = re.compile(r"(?<![\w.])[-−]?\d[\d,]*(?:\.\d+)?")


# ---------------------------------------------------------------- reading printed options

def _f(s: str) -> float | None:
    s = s.replace(",", "")
    try:
        if "/" in s:
            a, b = s.split("/", 1)
            return float(a) / float(b)
        return float(s)
    except (ValueError, ZeroDivisionError):
        return None


_SURD = re.compile(r"^(-?)(\d*(?:\.\d+)?)(π|√(\d+)|√π)?(?:/(\d+))?$")


def value(text: str) -> float | tuple | None:
    """The number (or the point) an option prints, or None for an expression or a sentence."""
    t = str(text).strip().replace(MINUS, "-").replace("–", "-")
    t = UNIT_SUFFIX.sub("", t).replace("$", "").replace("%", "").strip()
    m = re.fullmatch(r"\((.+?),\s*(.+?)\)", t)
    if m:
        a, b = value(m.group(1)), value(m.group(2))
        return (a, b) if isinstance(a, float) and isinstance(b, float) else None
    if re.fullmatch(r"-?[\d,]*\.?\d+(?:/\d+)?", t):
        return _f(t)
    m = _SURD.match(t.replace(" ", ""))
    if m and (m.group(2) or m.group(3)):
        sign, coef, sym, rad, den = m.groups()
        v = float(coef) if coef else 1.0
        if sym == "π":
            v *= math.pi
        elif sym == "√π":
            v *= math.sqrt(math.pi)
        elif rad:
            v *= math.sqrt(int(rad))
        if den:
            v /= int(den)
        return -v if sign else v
    m = re.fullmatch(r"\((-?\d+)/(\d+)\)π", t)
    if m:
        return int(m.group(1)) / int(m.group(2)) * math.pi
    return None


def same(a, b) -> bool:
    if isinstance(a, tuple) and isinstance(b, tuple):
        return all(same(x, y) for x, y in zip(a, b))
    if isinstance(a, float) and isinstance(b, float):
        return abs(a - b) <= 1e-9 * max(1.0, abs(a), abs(b))
    return False


def is_prose(text: str) -> bool:
    return len(re.findall(r"[A-Za-z]{2,}", text)) >= 4


def features(text: str, v) -> set[str]:
    """What an option looks like at a glance, one feature at a time."""
    t = text.strip()
    f = set()
    if is_prose(t):
        if NEGATION.search(t):
            f.add("negation")
        if HEDGE.search(t):
            f.add("hedge")
        if ABSOLUTE.search(t):
            f.add("absolute")
        if re.search(r"\d", t):
            f.add("number")
        return f
    if t.startswith(("-", MINUS)) or (isinstance(v, float) and v < 0):
        f.add("negative")
    if "/" in t:
        f.add("fraction")
    if re.search(r"\d\.\d", t):
        f.add("decimal")
    if "√" in t:
        f.add("radical")
    if "π" in t:
        f.add("pi")
    bare = UNIT_SUFFIX.sub("", t)
    if re.search(r"[A-Za-z]", bare.replace("π", "")):
        f.add("letter")
    if bare != t or "$" in t or "%" in t:
        f.add("unit")
    if "(" in t:
        f.add("parenthesis")
    if re.search(r"[<>≤≥]", t):
        f.add("inequality")
    if isinstance(v, tuple):
        if any(x < 0 for x in v):
            f.add("negative coordinate")
    return f


def question_of(stem: str) -> str:
    """The sentence that asks: the last one, which is where the SAT puts the question."""
    s = stem.replace("\n", " ").strip()
    parts = re.split(r"(?<=[.?!])\s+(?=[A-Z])", s)
    return parts[-1] if parts else s


def numbers(text: str) -> set[float]:
    out = set()
    for m in NUM.finditer(text or ""):
        x = _f(m.group().replace(MINUS, "-"))
        if x is not None:
            out.add(round(abs(x), 6))
    return out


def page_numbers(it) -> set[float]:
    """Every number printed on the page: stem, table, figure labels, options, key."""
    out = numbers(it.stem) | numbers(" ".join(it.choices)) | numbers(str(it.key))
    if it.table:
        out |= numbers(" ".join(str(c) for row in it.table for c in (row if isinstance(row, (list, tuple)) else [row])))
    if it.figure:
        out |= numbers(" ".join(re.findall(r">([^<]+)<", it.figure)))
    # a number and its fraction parts print separately; 3/4 also reads as 0.75
    for m in re.finditer(r"(\d+)\s*/\s*(\d+)", it.stem):
        x = _f(f"{m.group(1)}/{m.group(2)}")
        if x is not None:
            out.add(round(x, 6))
    return out


def untraceable(reason: str, page: set[float]) -> list[str]:
    bad = []
    for m in NUM.finditer(reason):
        x = _f(m.group().replace(MINUS, "-"))
        if x is None:
            continue
        a = round(abs(x), 6)
        if a in page or a in CONSTANTS:
            continue
        # a name may quote a step one operation from the page: twice, half, ten times, a square
        if any(abs(a - p * k) < 1e-6 for p in page for k in (2, 0.5, 3, 1 / 3, 4, 0.25, 10, 0.1, 100, 0.01)) \
                or any(abs(a - p * p) < 1e-6 or abs(a - p - 1) < 1e-6 or abs(a - p + 1) < 1e-6 for p in page):
            continue
        bad.append(m.group())
    return bad


def first_word_is_verb(reason: str) -> bool:
    w = reason.strip().split()
    if not w:
        return False
    w0 = w[0].lower().strip(",:;")
    return w0.endswith("ed") or w0 in VERBISH or w0.endswith("n't")


SIMPLE = (2, 3, 4, 10, 100, 0.5, 1 / 3, 0.25, 0.1, 0.01, -1, -2, -0.5)


def related(a: float, b: float) -> bool:
    if a == 0 or b == 0:
        return False
    r = b / a
    return (any(abs(r - k) < 1e-9 * max(1, abs(k)) for k in SIMPLE)
            or abs(a * b - 1) < 1e-9 or abs(a * b + 1) < 1e-9
            or abs(b - a * a) < 1e-9 * max(1, abs(b)) or abs(a - b * b) < 1e-9 * max(1, abs(a)))


# ---------------------------------------------------------------- one item

def audit_item(it, page: set[float]) -> tuple[dict[str, list[str]], list]:
    """{class: [detail, ...]} for one multiple-choice item, and its drift observations."""
    out: dict[str, list[str]] = collections.defaultdict(list)
    ki = LETTERS.index(it.answer)
    ch, rs = it.choices, it.reasons
    vals = [value(c) for c in ch]
    kv = vals[ki]
    q = question_of(it.stem)
    wrong = [i for i in range(len(ch)) if i != ki]

    # labels
    names = [rs[i] for i in wrong]
    for i in wrong:
        r = (rs[i] or "").strip()
        if not r or r == FILLER or GENERIC.match(r) or len(r.split()) < 2:
            out["L_generic"].append(f"{LETTERS[i]}: {r or '(empty)'}")
            continue
        bad = untraceable(r, page)
        if bad:
            out["L_number"].append(f"{LETTERS[i]} quotes {', '.join(bad)}: {r}")
        if not first_word_is_verb(r):
            out["L_frame"].append(f"{LETTERS[i]}: {r}")
    named = [n for n in names if n and n != FILLER]
    if len(set(named)) < len(named):
        dup = [n for n, c in collections.Counter(named).items() if c > 1]
        out["L_dup"].append("; ".join(dup))

    # giveaways
    normed = [re.sub(r"\s+", "", str(c).replace(MINUS, "-")) for c in ch]
    for a in range(4):
        for b in range(a + 1, 4):
            if normed[a] == normed[b] or (vals[a] is not None and same(vals[a], vals[b])):
                if ki in (a, b):
                    out["G_eqkey"].append(f"{LETTERS[a]} {ch[a]} = {LETTERS[b]} {ch[b]}")
                else:
                    out["G_dup"].append(f"{LETTERS[a]} {ch[a]} = {LETTERS[b]} {ch[b]}")
    feats = [features(c, v) for c, v in zip(ch, vals)]
    if hands_the_key_over(ch, it.answer):
        out["G_shape"].append(f"key {ch[ki]!r} alone in its shape")
    # Each signal singles out one option (or, for G_ap, the middle two). The item records whether a
    # signal fired at all and whether it pointed at the key, so a template's rate can be set against
    # chance: a signal that lands on the key no more often than on a wrong option gives nothing away.
    signals = {}
    for feat in sorted(set().union(*feats)):
        has = [feat in f for f in feats]
        if sum(has) == 1:
            signals.setdefault("G_odd", []).append((has.index(True), f"only one option is {feat}"))
        elif sum(has) == 3:
            signals.setdefault("G_odd", []).append((has.index(False), f"one option is not {feat}"))
    nums = [v for v in vals if isinstance(v, float)]
    if len(nums) == 4:
        edges = [sum(related(nums[a], nums[b]) for b in range(4) if b != a) for a in range(4)]
        top = max(edges)
        if top >= 2 and edges.count(top) == 1:
            signals["G_hub"] = [(edges.index(top), f"option relates to {top} others by x2, /2, sign, reciprocal..., "
                                                    f"the rest at most {sorted(edges)[-2]}")]
        s = sorted(nums)
        d = [s[i + 1] - s[i] for i in range(3)]
        if d[0] > 0 and all(abs(x - d[0]) <= 1e-9 * max(1, abs(d[0])) for x in d):
            signals["G_ap"] = [((nums.index(s[1]), nums.index(s[2])), f"evenly spaced by {d[0]:g}")]
        for a in range(4):
            rest = [nums[b] for b in range(4) if b != a]
            spread = max(rest) - min(rest)
            gap = min(abs(nums[a] - x) for x in rest)
            if spread > 0 and gap >= 3 * spread:
                signals.setdefault("G_outlier", []).append((a, f"{ch[a]} sits {gap / spread:.1f} spreads from "
                                                                f"the other three"))
        mids = [a for a in range(4) if any(abs(nums[a] - (nums[b] + nums[c]) / 2) <= 1e-9 * max(1, abs(nums[a]))
                                           for b in range(4) for c in range(b + 1, 4) if a not in (b, c))]
        if len(mids) == 1 and "G_ap" not in signals:
            signals["G_mid"] = [(mids[0], f"{ch[mids[0]]} is the midpoint of two other options")]
    if all(is_prose(c) for c in ch):
        lens = sorted(((len(c), i) for i, c in enumerate(ch)), reverse=True)
        if lens[0][0] >= 1.15 * lens[1][0]:
            signals["G_long"] = [(lens[0][1], f"longest by {lens[0][0] - lens[1][0]} characters")]
    for k, hits in signals.items():
        on_key = [d for who, d in hits if who == ki or (isinstance(who, tuple) and ki in who)]
        out["sig:" + k].append(hits[0][1])
        if on_key:
            out[k].append(on_key[0])

    # implausible
    if isinstance(kv, float):
        measure = bool(MEASURE.search(q)) and not re.search(r"\bvalue of\b|\bchange\b|\bdifference\b", q, re.I)
        for i in wrong:
            v = vals[i]
            if not isinstance(v, float):
                continue
            r = rs[i] or ""
            if measure and kv >= 0 and v < 0 and not EXPLAINS_SIGN.search(r):
                out["P_neg"].append(f"{LETTERS[i]} {ch[i]}: {r}")
            if re.search(r"probability", q, re.I) and 0 <= kv <= 1 and (v > 1 or v < 0):
                out["P_prob"].append(f"{LETTERS[i]} {ch[i]}: {r}")
            if re.search(r"what percent(age)? of (the|all|its)\b", q, re.I) and 0 <= kv <= 100 \
                    and (v > 100 or v < 0) and not re.search(r"increase|more than|greater|change", q, re.I):
                out["P_pct"].append(f"{LETTERS[i]} {ch[i]}: {r}")
            if kv != 0 and v != 0 and (abs(v / kv) >= 100 or abs(v / kv) <= 0.01) and not EXPLAINS_SIZE.search(r):
                out["P_mag"].append(f"{LETTERS[i]} {ch[i]} vs key {ch[ki]}: {r}")
            if re.search(r"\bhow many\b", q, re.I) and float(kv).is_integer() and not float(v).is_integer() \
                    and not re.search(r"equivalent|\(1 [a-z]+ =", it.stem) \
                    and "/" not in ch[ki] and "." not in ch[ki]:
                out["P_count"].append(f"{LETTERS[i]} {ch[i]}: {r}")
            if re.search(r"triangle", it.stem, re.I) and re.search(r"\bangle\b|degrees", q, re.I) \
                    and not re.search(r"\b(tangent|sine|cosine|sin|cos|tan|ratio|area|length|side)\b", q, re.I) \
                    and 0 < kv < 180 and "π" not in ch[ki] and (v >= 180 or v <= 0):
                out["P_angle"].append(f"{LETTERS[i]} {ch[i]}: {r}")

    # drift observations: (name pattern, relation to the key, printed in the stem)
    obs = []
    stem_nums = numbers(it.stem)
    if isinstance(kv, float):
        for i in wrong:
            v = vals[i]
            r = rs[i] or ""
            if not isinstance(v, float) or not r or r == FILLER:
                continue
            ratio = round(v / kv, 6) if kv else None
            diff = round(v - kv, 6)
            obs.append((norm_reason(r), ratio, diff, round(abs(v), 6) in stem_nums, LETTERS[i], ch[i], r))
    return out, obs


def norm_reason(reason: str) -> str:
    return " ".join(re.sub(r"[-−]?\d[\d.,/]*", "#", reason.lower()).split())


def label_only(reason: str, page: set[float]) -> list[str]:
    r = (reason or "").strip()
    out = []
    if not r or r == FILLER or GENERIC.match(r) or len(r.split()) < 2:
        out.append("L_generic")
    else:
        if untraceable(r, page):
            out.append("L_number")
        if not first_word_is_verb(r):
            out.append("L_frame")
    return out


# ---------------------------------------------------------------- the run

def drift(obs_by_t: dict) -> dict:
    """{(template, seed): [detail]} where a name breaks the pattern it keeps in its own template."""
    flagged = collections.defaultdict(list)
    for t, rows in obs_by_t.items():
        by_name = collections.defaultdict(list)
        for seed, o in rows:
            by_name[o[0]].append((seed, o))
        for name, inst in by_name.items():
            if len(inst) < 8:
                continue
            best = None
            for what, idx in (("ratio", 1), ("diff", 2)):
                vals = [o[idx] for _, o in inst if o[idx] is not None]
                if not vals:
                    continue
                mode, n = collections.Counter(vals).most_common(1)[0]
                share = n / len(inst)
                if best is None or share > best[2]:
                    best = (what, idx, share, mode)
            in_stem = sum(o[3] for _, o in inst) / len(inst)
            if in_stem >= 0.75 and (best is None or in_stem >= best[2]):
                if in_stem < 1:
                    for seed, o in inst:
                        if not o[3]:
                            flagged[(t, seed)].append(f"{o[4]} {o[5]}: '{o[6]}' is a stem number in "
                                                      f"{in_stem:.0%} of its draws, not here")
                continue
            if best and best[2] >= 0.75 and best[2] < 1 and not (best[0] == "ratio" and best[3] == 1):
                what, idx, share, mode = best
                for seed, o in inst:
                    if o[idx] != mode:
                        rel = f"key x {mode:g}" if what == "ratio" else f"key + {mode:g}"
                        flagged[(t, seed)].append(f"{o[4]} {o[5]}: '{o[6]}' is {rel} in {share:.0%} of its "
                                                  f"draws, not here ({what} {o[idx]})")
    return flagged


def run(names: list[str], seeds: int):
    per_t = {}
    samples = collections.defaultdict(lambda: collections.defaultdict(list))
    items = {}
    obs_by_t = collections.defaultdict(list)
    for name in names:
        c = collections.Counter()
        spread = collections.Counter()
        spr = collections.Counter()
        for seed in range(seeds):
            try:
                it = generate(name, seed)
            except Exception as exc:                                  # noqa: BLE001
                c["error"] += 1
                samples[name]["error"].append((seed, f"{type(exc).__name__}: {exc}"))
                continue
            page = page_numbers(it)
            if it.fmt != "mcq":
                c["spr"] += 1
                for m in it.spr_mistakes:
                    for k in label_only(m.reason, page):
                        spr[k] += 1
                continue
            c["mcq"] += 1
            c["distractors"] += 3
            spread[it.answer] += 1
            flags, obs = audit_item(it, page)
            for o in obs:
                obs_by_t[name].append((seed, o))
            for k, v in flags.items():
                c[k] += 1
                if k == "G_odd":
                    c["G_odd:" + v[0]] += 1
                if not k.startswith("sig:"):
                    samples[name][k].append((seed, v))
            items[(name, seed)] = it
        per_t[name] = {"counts": c, "spread": spread, "spr": spr}
    for (t, seed), details in drift(obs_by_t).items():
        per_t[t]["counts"]["L_drift"] += 1
        samples[t]["L_drift"].append((seed, details))
    return per_t, samples, items


def biased(c, k: str) -> bool:
    """Does this signal find the key in this template far more often than chance?"""
    fired = c["sig:" + k]
    need = 0.9 if SIGNALS[k] >= 0.5 else 2 * SIGNALS[k]
    return bool(fired) and c[k] / fired >= need and c[k] >= 0.25 * max(c["mcq"], 1)


def rate(n: int, d: int) -> str:
    return f"{1000 * n / d:.0f}" if d else "-"


def show(it, extra: str = "") -> str:
    lines = [f"    [{it.template} seed {it.seed} {it.difficulty}] {extra}"]
    stem = " ".join(it.stem.split())
    lines.append("      " + (stem if len(stem) < 400 else stem[:400] + " ..."))
    for i, (c, r) in enumerate(zip(it.choices, it.reasons)):
        mark = "*" if LETTERS[i] == it.answer else " "
        lines.append(f"     {mark}{LETTERS[i]}) {c}   <- {r if r else 'KEY'}")
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--topic", action="append", help="topic slug (repeatable)")
    ap.add_argument("--template", action="append", help="template name (repeatable)")
    ap.add_argument("--seeds", type=int, default=40, help="seeds 0..N-1 per template (default 40)")
    ap.add_argument("--worst", type=int, default=25, help="worst templates to list")
    ap.add_argument("--examples", type=int, default=2, help="sample draws per worst template")
    ap.add_argument("--spread", action="store_true", help="print every template's key letter spread")
    ap.add_argument("--json", help="write per-template counts here")
    a = ap.parse_args()

    names = sorted(n for n in templates() if not topic_of(n).startswith("rw_"))
    if a.topic:
        names = [n for n in names if topic_of(n) in a.topic]
    if a.template:
        names = [n for n in names if n in a.template]
    if not names:
        print("no math template matches")
        return 2
    per_t, samples, items = run(names, a.seeds)

    # ---- totals
    tot = collections.Counter()
    for v in per_t.values():
        tot.update(v["counts"])
    mcq = tot["mcq"]
    print(f"trap audit: {len(names)} templates x {a.seeds} seeds: {mcq:,} multiple-choice draws "
          f"({tot['distractors']:,} traps), {tot['spr']:,} grid-in draws, {tot['error']} errors")
    print("\nclass       items  per 1,000 MCQ draws  templates hit   (signals: fired, on the key, chance,"
          " templates giving the key away)")
    for group, cls in CLASSES.items():
        for k in cls:
            hit = sum(1 for v in per_t.values() if v["counts"][k])
            line = f"  {k:<10}{tot[k]:>7}  {rate(tot[k], mcq):>8}            {hit:>4}"
            if k in SIGNALS:
                fired = tot["sig:" + k]
                line += (f"   fired {fired}, on key {tot[k] / max(fired, 1):.0%} vs chance {SIGNALS[k]:.0%}, "
                         f"{sum(1 for t in per_t if biased(per_t[t]['counts'], k))} templates")
            print(line)
    odd = collections.Counter({k[6:]: v for k, v in tot.items() if k.startswith("G_odd:")})
    if odd:
        print("\nG_odd on the key, by feature (items): " + ", ".join(f"{k} {v}" for k, v in odd.most_common(12)))
    spr = collections.Counter()
    for v in per_t.values():
        spr.update(v["spr"])
    if tot["spr"]:
        print(f"\ngrid-in named wrong values ({tot['spr']:,} draws): "
              + ", ".join(f"{k} {spr[k]}" for k in ("L_generic", "L_number", "L_frame")))

    # ---- key spread
    skew = []
    lone = collections.Counter()
    for t, v in per_t.items():
        n = sum(v["spread"].values())
        if n >= 10:
            letter, top = v["spread"].most_common(1)[0]
            if top / n >= 0.70:
                skew.append((top / n, t, letter, dict(v["spread"])))
            lone[letter if top / n >= 0.70 else "-"] += 1
    allspread = collections.Counter()
    for v in per_t.values():
        allspread.update(v["spread"])
    print(f"\nkey letters overall: " + ", ".join(f"{k} {allspread[k]} ({rate(allspread[k], mcq)})" for k in LETTERS))
    print(f"templates with one key letter on 70%+ of draws: {len(skew)} of "
          f"{sum(1 for v in per_t.values() if sum(v['spread'].values()) >= 10)} "
          f"(by letter: {', '.join(f'{k} {lone[k]}' for k in LETTERS if lone[k])}); "
          f"on 100%: {sum(1 for s in skew if s[0] == 1)}")

    # ---- per topic
    by_topic = collections.defaultdict(collections.Counter)
    for t, v in per_t.items():
        by_topic[topic_of(t)].update(v["counts"])
    cols = ("L_generic", "L_dup", "L_number", "L_drift", "L_frame", "G_dup", "G_eqkey", "G_shape", "G_odd",
            "G_hub", "G_ap", "G_outlier", "G_mid", "G_long", "P_neg", "P_prob", "P_pct", "P_mag", "P_count",
            "P_angle")
    print("\nper topic, per 1,000 MCQ draws (G_odd..G_long: draws where the signal lands on the key)")
    print(f"  {'topic':<38}{'MCQ':>6} " + " ".join(f"{k[:7]:>7}" for k in cols))
    for tp in sorted(by_topic):
        c = by_topic[tp]
        print(f"  {tp:<38}{c['mcq']:>6} " + " ".join(f"{rate(c[k], c['mcq']):>7}" for k in cols))

    # ---- worst templates
    def counted(t):
        c = per_t[t]["counts"]
        return [k for k in SEVERE if c[k] and (k not in SIGNALS or biased(c, k))]

    def score(t):
        c = per_t[t]["counts"]
        return sum(c[k] for k in counted(t)) / max(c["mcq"], 1)
    worst = sorted((t for t in per_t if per_t[t]["counts"]["mcq"]), key=score, reverse=True)[:a.worst]
    print(f"\nworst {len(worst)} templates (flagged item-classes per draw; a signal class counts only where"
          f" the template gives the key away)")
    for t in worst:
        c = per_t[t]["counts"]
        hits = ", ".join(f"{k} {c[k]}" + (f"/{c['sig:' + k]}" if k in SIGNALS else "") for k in counted(t))
        print(f"  {score(t):5.2f}  {t:<44} {c['mcq']:>3} MCQ  {hits}")
    if a.examples:
        print("\nsample draws")
        for t in worst:
            print(f"  == {t}")
            c = per_t[t]["counts"]
            shown = set()
            for k in sorted(counted(t), key=lambda k: -c[k])[:2]:
                for seed, det in samples[t][k][:a.examples]:
                    if (t, seed) in items and (t, seed, k) not in shown:
                        shown.add((t, seed, k))
                        print(show(items[(t, seed)], f"{k}: {'; '.join(det)[:300]}"))
    if a.spread or skew:
        print("\nkey letter spread, templates at 70%+ on one letter" if not a.spread else "\nkey letter spread")
        rows = sorted(per_t) if a.spread else [s[1] for s in sorted(skew, reverse=True)]
        for t in rows:
            sp = per_t[t]["spread"]
            if sum(sp.values()):
                print(f"  {t:<46} " + " ".join(f"{k}{sp[k]:>3}" for k in LETTERS))
    if a.json:
        with open(a.json, "w") as f:
            json.dump({t: {"topic": topic_of(t), "counts": dict(v["counts"]), "spread": dict(v["spread"]),
                           "spr": dict(v["spr"]),
                           "samples": {k: [[s, d] for s, d in vv[:5]] for k, vv in samples[t].items()}}
                       for t, v in per_t.items()}, f, indent=1, ensure_ascii=False)
    return 0


if __name__ == "__main__":
    sys.exit(main())
