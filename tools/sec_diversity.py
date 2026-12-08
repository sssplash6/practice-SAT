"""Standard English Conventions (grammar) diversity: how much the Boundaries and Form, Structure, and Sense
items repeat, in the bank and in what a student meets, against College Board's own items.

    PYTHONPATH=. .venv/bin/python tools/sec_diversity.py                 # bank + simulations (about 6 minutes)
    PYTHONPATH=. .venv/bin/python tools/sec_diversity.py --bank-only     # bank tables only (seconds)
    PYTHONPATH=. .venv/bin/python tools/sec_diversity.py --modules 300 --learners 30 --json out.json

Part A, the bank: per skill, ours (satbank/rw/<skill>*.json) beside the official items
(material/rw/cb_api/<skill>.json), on one yardstick computed the same way for both:

  rule      Boundaries: the key's boundary (period, comma + conjunction, none, colon, ...), read off the options;
            Form, Structure, and Sense: agreement, finite/nonfinite, tense, pronoun, plural/possessive, modifier
            (ours from the template code, official from the rationale's "convention being tested", else read off
            the options the same way as ours; the option reader's agreement with our codes is printed)
  optset    the distractor set: the four options' shapes (words masked, punctuation and function words kept),
            order-insensitive, e.g. {w, w | w w | w. W | w; w}
  keyform   the key's own shape
  frame     the words around the blank, content words masked (2 before, 2 after)
  opener    the first 3 tokens of the passage, masked
  sentopen  the first 3 tokens of the sentence holding the blank, masked
  area      subject area by keywords (life science, earth/space, physical/tech/medicine, history, arts, social)
  where     blank position: which sentence (last / earlier) and where in it (start / middle / end)

Part B, what a student meets, built in-process on a throwaway database (never the live one):

  modules   R&W sections: module 1 then module 2 (lower or upper by turns) through blueprint.module, the
            function api_tests.fresh_module calls, module 2's builder knowing module 1's items as /begin does
  practice  10-question drills through drill.create / drill.answer / drill.next_question (the /practice path),
            per scope (Boundaries, FSS, both); simulated answers right with p = .85 / .70 / .50 by tier; each
            learner does consecutive sets; ratings priors written as at launch

For each set: the share of sets that show some value twice, and the mean repeated pairs, per feature; beside
the same composition (skill and tier per slot) drawn at random from our bank and from the official bank.
"Design" repeats (a repair after a miss, an open mistake served again) are counted apart: "served (no repairs)"
drops those slots and "official, same slots" draws official items for just the slots left.
Also printed: how many of module 2's grammar questions share a template, rule or distractor set with module 1's
(served, and both drawn at random), the same for the weekly paper's slots, and the rule mix served beside the
bank's and the official share (with served questions per bank item for each template).
"""

from __future__ import annotations

import argparse
import atexit
import glob
import json
import math
import os
import random
import re
import secrets
import shutil
import sys
import tempfile
import time
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS = ("boundaries", "form_structure_and_sense")
SHORT = {"boundaries": "BND", "form_structure_and_sense": "FSS"}
TIERS = ("easy", "medium", "hard")

# ------------------------------------------------------------------ loading


def ours(skill: str) -> list[dict]:
    out = []
    for path in sorted(glob.glob(os.path.join(ROOT, "satbank", "rw", f"{skill}*.json"))):
        for it in json.load(open(path, encoding="utf-8"))["items"]:
            out.append({**it, "skill": skill, "src": "ours", "file": os.path.basename(path)})
    return out


def official(skill: str) -> list[dict]:
    path = os.path.join(ROOT, "material", "rw", "cb_api", f"{skill}.json")
    return [{**it, "id": it["cb_id"], "skill": skill, "src": "cb"} for it in json.load(open(path, encoding="utf-8"))["items"]]


# ------------------------------------------------------------------ tokens and masks

TOKEN = re.compile(r"_{3,}|[A-Za-z][A-Za-z’'\-]*|\d[\d,.]*\d|\d|[^\sA-Za-z\d]")
FUNC = set("""a an the this that these those it its it’s they their them there he she his her him we our you
one of in on at by for to from with without into onto over under about after before during since until as
and but or nor so yet if when while because although though whereas however therefore thus moreover indeed
instead rather also even still then later meanwhile furthermore nevertheless consequently which who whom whose
what where why how is are was were be been being has have had having do does did will would can could may
might must should not no than such both either neither each many most more some all other""".split())
CONTRACT = {"it’s", "they’re", "it's", "they're", "who’s", "who's", "there’s", "there's"}
PRON = {"it", "its", "it’s", "it's", "they", "their", "them", "they’re", "they're", "theirs", "he", "she", "his",
        "her", "him", "hers", "we", "us", "our", "you", "your", "one", "one’s", "this", "these", "that", "those",
        "there", "itself", "themselves", "himself", "herself", "both", "each", "who", "whom", "whose", "which"}
ADVERBS = {"however", "though", "therefore", "thus", "moreover", "indeed", "instead", "rather", "also", "still",
           "then", "later", "meanwhile", "furthermore", "nevertheless", "consequently", "hence", "nonetheless",
           "even", "for", "in", "as", "besides", "otherwise", "accordingly", "similarly", "likewise", "regardless"}
CONJ = {"and", "but", "or", "so", "yet", "nor"}
AUX = {"is", "are", "was", "were", "be", "been", "being", "has", "have", "had", "having", "do", "does", "did",
       "will", "would", "can", "could", "may", "might", "must", "should", "shall"}


def tokens(text: str) -> list[str]:
    return TOKEN.findall(text or "")


def mask(tok: str) -> str:
    if tok.startswith("___"):
        return "_"
    if not tok[0].isalnum():
        return {"\u2013": "<dash>", "\u2014": "<dash>", "’": "'", "“": '"', "”": '"'}.get(tok, tok)
    if tok[0].isdigit():
        return "#"
    low = tok.lower()
    if low in FUNC or low in CONTRACT:
        return low
    return "N" if tok[0].isupper() else "w"


def squash(parts: list[str]) -> str:
    """Joined masks, runs of one content mask collapsed (a three-word name is one N)."""
    out: list[str] = []
    for p in parts:
        if out and p in ("w", "N") and out[-1] == p:
            continue
        out.append(p)
    s = ""
    for p in out:
        s += p if (not p[0].isalnum() and p not in ("_", "#")) or not s else " " + p
    return s.strip()


def opt_shape(opt: str) -> str:
    """An option's shape: punctuation and function words kept, content words w (W when capitalised),
    verb-ish endings kept on content words (Ving, Ved, Vs) so verb-form sets show."""
    parts = []
    toks = tokens(opt)
    if len(toks) > 7:
        return "LONG"
    for t in toks:
        m = mask(t)
        if m in ("w", "N"):
            low = t.lower()
            if "’" in low or "'" in low:
                m = "w's" if re.search(r"[’']s$", low) else "ws'" if re.search(r"s[’']$", low) else "w'"
            elif len(toks) <= 3 and low.endswith("ing"):
                m = "Ving"
            elif len(toks) <= 3 and low.endswith("ed"):
                m = "Ved"
            elif low.endswith("s") and not low.endswith("ss"):
                m = "ws"
            elif m == "N":
                m = "W"
        parts.append(m)
    return squash(parts) or "(empty)"


def bnd_shape(opt: str) -> str:
    """A Boundaries option's shape: only the marks and function words matter; a word is w, W after an end mark."""
    s = opt_shape(opt)
    if s == "LONG":
        return s
    s = re.sub(r"(?<![\w'])(ws'|w's|w'|ws|Ved|Ving|W)(?![\w'])", "w", s)
    s = re.sub(r"([.?!]) w\b", r"\1 W", s)
    return squash(s.split(" ")) if " w w" in s else s


# ------------------------------------------------------------------ passage geometry

PROFILE = re.compile(r"^[A-Z][a-z\u00e9]+(?:an|ian|ese|ish|i|ic|ch|sh|ean|er)(?:[ -][A-Z][a-z]+(?:an|ian|ese|ish|i|ic))?"
                     r"\s(?:[a-z\-]+\s){1,2}[A-Z]")
SENT_END = re.compile(r"(?<=[.?!])[”\"’)]?\s+(?=[A-Z“\"(])")


def sentences(passage: str) -> list[str]:
    return [s for s in SENT_END.split(passage) if s.strip()]


def where(passage: str) -> tuple[str, str, int]:
    sents = sentences(passage)
    k = next((i for i, s in enumerate(sents) if "___" in s), len(sents) - 1)
    which = "last" if k == len(sents) - 1 else "first" if k == 0 else "middle"
    s = sents[k]
    before = len(tokens(s.split("___")[0]))
    whole = max(1, len(tokens(s)))
    pos = before / whole
    inside = "start" if pos < 1 / 3 else "end" if pos > 2 / 3 else "middle"
    return which, inside, len(sents)


def frame(passage: str, k: int = 2) -> str:
    toks = tokens(passage)
    i = next((j for j, t in enumerate(toks) if t.startswith("___")), None)
    if i is None:
        return "?"
    return squash([mask(t) for t in toks[max(0, i - k):i + k + 1]])


def opener(text: str, k: int = 3) -> str:
    return squash([mask(t) for t in tokens(text)[:k]])


def sent_opener(passage: str) -> str:
    sents = sentences(passage)
    s = next((x for x in sents if "___" in x), sents[-1] if sents else "")
    return opener(s)


# ------------------------------------------------------------------ rules

BND_OF_CODE = {"S1_period": "period", "S1_comma_conj": "comma+conj", "S1_adverb": "adverb", "S1_semicolon": "semicolon",
               "S1_colon_clauses": "colon", "S2_colon": "colon", "S2_trailing": "comma", "S2_intro_comma": "comma",
               "S3_comma_pair": "comma", "S3_dash_pair": "dash", "S4_restrictive": "none", "S4_object": "none",
               "S4_subj_verb": "none", "S4_compound": "none", "S5_series": "comma", "S6_question": "question"}
FSS_OF_CODE = {"R1": "agreement", "R2": "finite/nonfinite", "R3": "modifier", "R4": "tense", "R5": "pronoun",
               "R6": "plural/possessive"}


def bnd_rule(it: dict) -> str:
    """The boundary the key puts in, read off the options (the same reader for ours and official)."""
    opts = it["options"]
    key = opts["ABCD".index(it["answer_letter"])]
    low = [t.lower() for t in tokens(key)]
    if any("?" in o for o in opts):
        return "question"
    marks = [t for t in low if not t[0].isalnum()]
    words = [t for t in low if t[0].isalnum()]
    if (";" in marks or "." in marks) and any(w in ADVERBS for w in words[1:]):
        return "adverb"
    if re.search(r",\s+(and|but|or|so|yet|nor)\b", key):
        return "comma+conj"
    if ")" in marks or "(" in marks:
        return "paren"
    if "\u2014" in marks or "\u2013" in marks:
        return "dash"
    if ":" in marks:
        return "colon"
    if ";" in marks:
        sent = next((s for s in sentences(it["passage"]) if "___" in s), "")
        rest = sent.replace("___", "")
        return "series;" if rest.count(";") or ("," in marks) else "semicolon"
    if "." in marks:
        return "period"
    if "," in marks:
        return "comma"
    return "none"


NONFINITE = re.compile(r"^(to \w+|having \w+|being \w+|\w+ing)$")


def verb_class(opt: str) -> tuple[str, str]:
    """(finite or nonfinite, tense) of a short verb option."""
    o = opt.lower().strip()
    w = o.split()
    if NONFINITE.match(o) and not (len(w) == 1 and w[0] in ("being", "having", "thing")):
        return "nonfinite", "none"
    if not w:
        return "?", "?"
    first = w[0]
    if first in ("will", "would", "shall"):
        return "finite", "future" + ("-perf" if "have" in w else "")
    if first == "had":
        return "finite", "past-perf"
    if first in ("has", "have"):
        return "finite", "present-perf"
    if first in ("was", "were", "did"):
        return "finite", "past"
    if first in ("is", "are", "am", "do", "does"):
        return "finite", "present"
    if first.endswith("ed"):
        return "finite", "past"
    return "finite", "present"


def fss_rule_read(it: dict) -> str:
    opts = it["options"]
    toks = [[t.lower() for t in tokens(o) if t[0].isalnum()] for o in opts]
    if sum(len(t) for t in toks) / 4 >= 5:
        return "modifier"
    common = set.intersection(*(set(t) for t in toks)) if toks else set()
    varying = {w for t in toks for w in t if w not in common}
    if varying and varying <= PRON | CONTRACT | {"is", "are", "was", "were", "has", "have"} and varying & PRON:
        return "pronoun"
    if any(("’" in w or "'" in w) and w not in CONTRACT for t in toks for w in t) or \
            all(len(t) >= 2 for t in toks) and len({tuple(x.rstrip("s’'") for x in t) for t in toks}) == 1:
        return "plural/possessive"
    classes = [verb_class(o) for o in opts]
    if sum(f == "nonfinite" for f, _ in classes) >= 2:
        return "finite/nonfinite"
    if len({t for _, t in classes}) >= 3:
        return "tense"
    return "agreement"


def fss_rule_cb(it: dict) -> str | None:
    m = re.search(r"convention being tested is (?:the )?([^.]*)\.", it.get("rationale", ""))
    if not m:
        return None
    s = m.group(1).lower()
    if "punctuation" in s:
        return None
    if "agreement" in s and "subject" in s:
        return "agreement"
    if "modifier" in s:
        return "modifier"
    if "tense" in s:
        return "tense"
    if "pronoun" in s or "determiner" in s:
        return "pronoun"
    if "plural" in s or "possessive noun" in s:
        return "plural/possessive"
    if "verb" in s:
        return "finite/nonfinite"
    return None


AREAS = {
    "life science": "species plant plants animal animals bird birds fish insect insects gene genes genetic cell cells "
                    "bacteria microbe microbes ecolog forest coral bee bees ant ants mammal mammals reptile frog frogs "
                    "tree trees seed seeds fungi fungus evolution evolved predator predators prey habitat biolog "
                    "botan zoolog flower flowers pollinat whale whales shark sharks lizard lizards beetle beetles "
                    "spider spiders primate primates monkey monkeys wolves ecosystem organism organisms leaves root roots",
    "earth/space": "planet planets star stars galaxy galaxies asteroid comet comets moon moons solar astronom geolog "
                   "volcano volcanic earthquake climate glacier glaciers ocean oceans mineral minerals rock rocks "
                   "sediment atmosphere telescope orbit orbits meteorite crater sea seafloor river rivers ice "
                   "rainfall drought weather soil",
    "physical/tech/medicine": "chemist chemistry physic physics physicist engineer engineers engineering robot robots "
                              "computer computers software algorithm material materials battery batteries molecule "
                              "molecules medical medicine patient patients disease diseases drug drugs vaccine protein "
                              "laboratory device devices technology invention invented alloy metal metals",
    "history/archaeology": "archaeolog archaeologist archaeologists ancient dynasty empire artifact artifacts excavat "
                           "tomb historian historians colonial medieval century centuries king queen emperor war "
                           "settlement settlers manuscript ruins",
    "arts/literature": "artist artists painter painting paintings sculpt sculptor sculpture novel novels poet poem "
                       "poems poetry author writer writers film films filmmaker music musician composer dance dancer "
                       "theater play playwright museum exhibit exhibition photograph photographer architect "
                       "architecture novelist literary fiction book books songs song album opera art",
    "social science": "economist economists economic economics psycholog psychologist sociolog sociologist survey "
                      "participants linguist linguists language languages election policy market markets consumer "
                      "consumers anthropolog anthropologist income workers voters children students study",
}
AREA_WORDS = {a: set(ws.split()) for a, ws in AREAS.items()}
AREA_STEMS = {"life science": ("ecolog", "biolog", "botan", "zoolog", "pollinat", "microb"),
              "earth/space": ("astronom", "geolog", "volcan", "glaci"),
              "physical/tech/medicine": ("chemi", "physic", "engineer", "technolog", "medic"),
              "history/archaeology": ("archaeolog", "excavat", "histor"),
              "arts/literature": ("sculpt", "paint", "literar", "poet", "novel", "artis"),
              "social science": ("psycholog", "sociolog", "anthropolog", "linguist", "econom")}


def area(passage: str) -> str:
    score = Counter()
    for w in re.findall(r"[a-z]+", passage.lower()):
        for a, ws in AREA_WORDS.items():
            if w in ws or w.startswith(AREA_STEMS[a]):
                score[a] += 1
    return score.most_common(1)[0][0] if score else "other"


# ------------------------------------------------------------------ features of one item


def features(it: dict) -> dict:
    opts = it["options"]
    key = opts["ABCD".index(it["answer_letter"])]
    shape = bnd_shape if it["skill"] == "boundaries" else opt_shape
    shapes = [shape(o) for o in opts]
    which, inside, nsent = where(it["passage"])
    if it["skill"] == "boundaries":
        rule = bnd_rule(it)
        code = it.get("template")
        code_rule = BND_OF_CODE.get(code) if code else None
        if code == "S5_series" and ";" in key:
            code_rule = "series;"         # a complex series; a simple one is a comma like the reader sees it
    else:
        code = it.get("template")
        code_rule = FSS_OF_CODE.get(code[:2]) if code else None
        read = fss_rule_read(it)
        rule = code_rule or fss_rule_cb(it) or read
    if it["skill"] == "form_structure_and_sense" and rule != "modifier":
        cls = []
        for o in opts:
            if rule in ("agreement", "finite/nonfinite", "tense") and len(o.split()) <= 3:
                f, t = verb_class(o)
                cls.append(f"{f[:3]}:{t}")
            else:
                cls.append(opt_shape(o))
        optset = " | ".join(sorted(cls))
    else:
        optset = " | ".join(sorted(shapes))
    return {
        "id": it["id"], "src": it["src"], "skill": it["skill"], "tier": it["tier"], "letter": it["answer_letter"],
        "code": code, "rule": rule, "code_rule": code_rule,
        "read_rule": bnd_rule(it) if it["skill"] == "boundaries" else fss_rule_read(it),
        "optset": optset, "optorder": " | ".join(shapes), "keyform": shape(key),
        "frame": frame(it["passage"]), "opener": opener(it["passage"]), "sentopen": sent_opener(it["passage"]),
        "area": area(it["passage"]), "where": f"{which}/{inside}", "nsent": nsent,
        "passage": it["passage"],
    }


SET_FEATURES = ("code", "rule", "optset", "keyform", "frame", "sentopen", "opener", "area")
LABEL = {"code": "same template (type)", "rule": "same rule tested", "optset": "same distractor set",
         "keyform": "same key shape", "frame": "same frame at the blank", "sentopen": "same blank-sentence opener",
         "opener": "same passage opener", "area": "same subject area", "item": "same item"}


# ------------------------------------------------------------------ bank statistics


def eff(counter: Counter) -> float:
    """Effective number of distinct values: exp(Shannon entropy)."""
    n = sum(counter.values())
    return math.exp(-sum(c / n * math.log(c / n) for c in counter.values() if c)) if n else 0.0


def share_table(name: str, mine: list[dict], cb: list[dict], key: str, top: int = 12, out=print) -> dict:
    a, b = Counter(f[key] for f in mine), Counter(f[key] for f in cb)
    na, nb = sum(a.values()), sum(b.values())
    out(f"  {name}: distinct ours {len(a)} (effective {eff(a):.1f}), official {len(b)} (effective {eff(b):.1f});"
        f" top-5 share ours {sum(c for _, c in a.most_common(5)) / na:.0%}, official {sum(c for _, c in b.most_common(5)) / nb:.0%}")
    rows = []
    for v, c in a.most_common(top):
        rows.append((v, c, c / na, b.get(v, 0) / nb))
        out(f"    {c:5d}  {c / na:6.1%}  official {b.get(v, 0) / nb:6.1%}   {v[:90]}")
    return {"distinct": len(a), "effective": round(eff(a), 1), "official_distinct": len(b),
            "official_effective": round(eff(b), 1), "top": [[v, c, round(p, 4), round(q, 4)] for v, c, p, q in rows]}


def rule_table(mine: list[dict], cb: list[dict], out=print) -> dict:
    a, b = Counter(f["rule"] for f in mine), Counter(f["rule"] for f in cb)
    na, nb = sum(a.values()), sum(b.values())
    out(f"  rule tested (ours vs official share; ratio > 1 means over-represented):")
    rows = {}
    for v in sorted(set(a) | set(b), key=lambda v: -a.get(v, 0)):
        p, q = a.get(v, 0) / na, b.get(v, 0) / nb
        rows[v] = [a.get(v, 0), round(p, 4), b.get(v, 0), round(q, 4)]
        out(f"    {v:20s} ours {a.get(v, 0):5d} {p:6.1%}   official {b.get(v, 0):4d} {q:6.1%}   ratio {p / q if q else float('inf'):4.1f}")
    return rows


def near_duplicates(items: list[dict], threshold: float = 0.35) -> list[tuple[float, str, str]]:
    """Pairs of passages that share most of their content words (Jaccard over words of 4+ letters)."""
    sets = []
    for f in items:
        ws = {w.lower() for w in re.findall(r"[A-Za-z’']{4,}", f["passage"]) if w.lower() not in FUNC}
        sets.append(ws)
    df = Counter(w for s in sets for w in s)
    index = defaultdict(list)
    for i, s in enumerate(sets):
        for w in s:
            if df[w] <= 25:
                index[w].append(i)
    pairs = Counter()
    for w, ids in index.items():
        for x in range(len(ids)):
            for y in range(x + 1, len(ids)):
                pairs[(ids[x], ids[y])] += 1
    out = []
    for (i, j), common in pairs.items():
        if common < 4:
            continue
        jac = len(sets[i] & sets[j]) / max(1, len(sets[i] | sets[j]))
        if jac >= threshold:
            out.append((round(jac, 2), items[i]["id"], items[j]["id"]))
    return sorted(out, reverse=True)


def bank_report(out=print) -> dict:
    report: dict = {}
    all_feats = {}
    for skill in SKILLS:
        mine = [features(it) for it in ours(skill)]
        cb = [features(it) for it in official(skill)]
        all_feats[skill] = (mine, cb)
        r: dict = {"n": len(mine), "official_n": len(cb)}
        out(f"\n=== {skill}: ours {len(mine)} items, official {len(cb)} ===")
        t = Counter(f["tier"] for f in mine)
        tc = Counter(f["tier"] for f in cb)
        out("  tiers ours " + " / ".join(f"{x} {t[x] / len(mine):.0%}" for x in TIERS)
            + "   official " + " / ".join(f"{x} {tc[x] / len(cb):.0%}" for x in TIERS))
        lt, lc = Counter(f["letter"] for f in mine), Counter(f["letter"] for f in cb)
        out("  key letter ours " + " ".join(f"{x} {lt[x] / len(mine):.0%}" for x in "ABCD")
            + "   official " + " ".join(f"{x} {lc[x] / len(cb):.0%}" for x in "ABCD"))
        r["tiers"] = {x: t[x] for x in TIERS}
        r["letters"] = {x: lt[x] for x in "ABCD"}
        r["official_letters"] = {x: lc[x] for x in "ABCD"}
        # the option reader against our own codes, so its reading of the official items can be trusted
        agree = sum(f["read_rule"] == f["code_rule"] for f in mine if f["code_rule"])
        known = sum(1 for f in mine if f["code_rule"])
        out(f"  option reader agrees with our template codes on {agree}/{known} ({agree / max(1, known):.0%})")
        r["reader_agreement"] = round(agree / max(1, known), 3)
        if skill == "boundaries":
            for f in mine:              # ours: the code says what it tests; the reader is for official items
                f["rule"] = "paren" if f["read_rule"] == "paren" else f["code_rule"] or f["rule"]
        r["rule"] = rule_table(mine, cb, out)
        codes = Counter(f["code"] for f in mine)
        out(f"  our template codes: {len(codes)}; largest {codes.most_common(1)[0][1]} items, smallest "
            f"{min(codes.values())}; top-3 share {sum(c for _, c in codes.most_common(3)) / len(mine):.0%}")
        # key letter per rule: can the key be guessed from the rule?
        lean = []
        for rule in sorted({f["rule"] for f in mine}):
            c = Counter(f["letter"] for f in mine if f["rule"] == rule)
            n = sum(c.values())
            if n >= 20:
                (L, k), = c.most_common(1)
                lean.append((k / n, rule, L, n))
        out("  key letter by rule, most lopsided (ours): " + "; ".join(f"{r_} {L} {p:.0%} of {n}" for p, r_, L, n in sorted(lean, reverse=True)[:4]))
        # option order: within one distractor set, is the key always in the same slot?
        by_set = defaultdict(Counter)
        for f in mine:
            by_set[f["optset"]][f["letter"]] += 1
        fixed = [(sum(c.values()), s, c.most_common(1)[0]) for s, c in by_set.items() if sum(c.values()) >= 15]
        for n, s, (L, k) in sorted(fixed, reverse=True)[:3]:
            out(f"    set used {n}x, key {L} {k / n:.0%}: {s[:70]}")
        for key, name in (("optset", "distractor set (option shapes, order-insensitive)"),
                          ("keyform", "key shape"), ("frame", "frame at the blank (2 words each side)"),
                          ("sentopen", "blank sentence opener (3 tokens)"), ("opener", "passage opener (3 tokens)"),
                          ("area", "subject area"), ("where", "blank position (sentence / inside it)")):
            r[key] = share_table(name, mine, cb, key, top=8 if key != "area" else 7, out=out)
        nm, nc = Counter(f["nsent"] for f in mine), Counter(f["nsent"] for f in cb)
        out("  sentences per passage ours " + " ".join(f"{k}:{nm[k] / len(mine):.0%}" for k in sorted(nm) if nm[k] / len(mine) >= .01)
            + "   official " + " ".join(f"{k}:{nc[k] / len(cb):.0%}" for k in sorted(nc) if nc[k] / len(cb) >= .01))
        nat = lambda fs: sum(bool(PROFILE.match(f["passage"])) for f in fs) / len(fs)
        r["profile_opener"] = [round(nat(mine), 4), round(nat(cb), 4)]
        out(f"  passages opening 'Nationality occupation Name' (e.g. 'Senegalese novelist Mohamed ...'): ours {nat(mine):.1%},"
            f" official {nat(cb):.1%}")
        dups = near_duplicates(mine)
        r["near_duplicates"] = len(dups)
        r["near_duplicate_examples"] = dups[:15]
        out(f"  near-duplicate passages inside our bank (content-word Jaccard >= 0.35): {len(dups)} pairs"
            + (f"; e.g. {', '.join(f'{a} ~ {b} ({j})' for j, a, b in dups[:4])}" if dups else ""))
        cross = near_duplicates(mine + cb, 0.35)
        crossed = [(j, a, b) for j, a, b in cross if (a in {f['id'] for f in cb}) != (b in {f['id'] for f in cb})]
        r["official_overlap"] = len(crossed)
        out(f"  our passages close to an official one (same test): {len(crossed)}"
            + (f"; e.g. {', '.join(f'{a} ~ {b} ({j})' for j, a, b in crossed[:3])}" if crossed else ""))
        report[skill] = r
    return report, all_feats


# ------------------------------------------------------------------ set statistics


def repeats(values: list) -> int:
    c = Counter(v for v in values if v is not None)
    return sum(n * (n - 1) // 2 for n in c.values())


class Tally:
    """Per feature: sets with some repeat, and repeated pairs, over many sets."""

    def __init__(self):
        self.sets = 0
        self.hit = Counter()
        self.pairs = Counter()
        self.top = defaultdict(Counter)      # which values repeat most

    def add(self, feats: list[dict], keys=SET_FEATURES + ("item",)):
        if not feats:
            return
        self.sets += 1
        for k in keys:
            vals = [f.get(k) if k != "item" else f["id"] for f in feats]
            p = repeats(vals)
            self.pairs[k] += p
            self.hit[k] += p > 0
            for v, n in Counter(vals).items():
                if n > 1:
                    self.top[k][v] += 1

    def row(self, k: str) -> tuple[float, float]:
        return (self.hit[k] / self.sets if self.sets else 0, self.pairs[k] / self.sets if self.sets else 0)


def letter_run(letters: list[str]) -> int:
    best = run = 0
    prev = None
    for L in letters:
        run = run + 1 if L == prev else 1
        prev = L
        best = max(best, run)
    return best


def baseline(compos: list[list[tuple[str, str]]], bank: dict, rng: random.Random) -> Tally:
    """The same skill/tier slots drawn at random from a bank (no item twice in a set)."""
    t = Tally()
    for slots in compos:
        picked, used = [], set()
        for skill, tier in slots:
            pool = [f for f in bank[(skill, tier)] if f["id"] not in used] or bank[(skill, tier)]
            f = rng.choice(pool)
            used.add(f["id"])
            picked.append(f)
        t.add(picked)
    return t


def print_tallies(title: str, cols: list[tuple[str, Tally]], out=print) -> dict:
    out(f"\n  {title}")
    out("    " + f"{'':28s}" + "".join(f"{name:>27s}" for name, _ in cols))
    out("    " + f"{'':28s}" + "".join(f"{'sets with a repeat / pairs':>27s}" for _ in cols))
    res = {}
    for k in ("item", "code", "rule", "optset", "keyform", "frame", "sentopen", "opener", "area"):
        line = f"    {LABEL[k]:28s}"
        for name, t in cols:
            hit, pairs = t.row(k)
            line += f"{'n/a':>27s}" if k == "code" and name.startswith("official") else f"{hit:>18.0%} / {pairs:5.2f}  "
            res.setdefault(name, {})[k] = [round(hit, 3), round(pairs, 3)]
        out(line)
    return res


# ------------------------------------------------------------------ simulations


def _setup_db():
    tmp = tempfile.mkdtemp(prefix="sec_div_")
    atexit.register(shutil.rmtree, tmp, True)          # the throwaway database goes when the run ends
    os.environ["SATF_DB"] = os.path.join(tmp, "sim.db")
    os.environ.setdefault("SATF_EMAIL_ONLY", "0")
    from server import db, deps, ratings
    db.init()
    # the server's startup schema migrations (server/app.py STARTUP); not the weekly paper, contests or the
    # daily challenge, which build questions of their own and play no part in a section or a drill
    for name in ("account", "achievements", "plan", "prefs", "progress", "words",
                 "api_practice", "api_tests", "api_today", "api_review", "reports", "sets", "api_admin"):
        init = deps.part(name, "init")
        if init is not None:
            init()
    ratings.write_priors()
    return tmp


def _rw_id(key: str, seed: int) -> str:
    from server import practice
    return practice.generate(key, seed).source_id


def simulate_modules(n: int, by_id: dict, rng: random.Random, out=print) -> dict:
    from server import api_tests, db, drill, practice
    sec = {"rw_boundaries": "boundaries", "rw_form_structure_and_sense": "form_structure_and_sense"}
    served, served_sec, m2_vs_m1 = Tally(), Tally(), Counter()
    compos, compos_sec, halves, mix = [], [], [], Counter()
    runs = Counter()
    resit: list[int] = []
    t0 = time.time()
    for i in range(n):
        # a Test-day R&W section, as api_tests builds it: module 1, remembered as /begin does
        # (api_tests._remember), then module 2 with whatever module 2 is told to avoid (m2_avoid)
        learner = "sim" + secrets.token_hex(6)
        db.ensure_learner(learner)
        m1 = api_tests.fresh_module(learner, "module1", False, "rw")
        db.remember(learner, [{"key": q["key"], "seed": q["seed"],
                               "stem_hash": drill._hash_of(q) if q.get("text") else practice.stem_hash(q["stem"])}
                              for q in m1 if "key" in q], api_tests.now())
        form2 = "module2_upper" if i % 2 else "module2_lower"
        avoid = api_tests.m2_avoid(m1, "rw") if hasattr(api_tests, "m2_avoid") else ()
        m2 = api_tests.fresh_module(learner, form2, False, "rw", avoid)
        both = []
        for mod in (m1, m2):
            feats = [by_id[_rw_id(q["key"], q["seed"])] for q in mod if q["topic"] in sec]
            served.add(feats)
            compos.append([(f["skill"], f["tier"]) for f in feats])
            runs[letter_run([f["letter"] for f in feats])] += 1
            mix.update((f["skill"], f["rule"]) for f in feats)
            mix.update((f["skill"], "code:" + f["code"]) for f in feats)
            both.append(feats)
        halves.append(([(f["skill"], f["tier"]) for f in both[0]], [(f["skill"], f["tier"]) for f in both[1]]))
        # the section's 14 grammar questions together
        served_sec.add(both[0] + both[1])
        compos_sec.append([(f["skill"], f["tier"]) for f in both[0] + both[1]])
        for k in ("code", "rule", "optset"):
            first = {f[k] for f in both[0]}
            m2_vs_m1[k] += sum(f[k] in first for f in both[1])
        if i % 4 == 0:
            # every fourth learner sits again: the first sitting is filed (a sessions row, as /start writes),
            # then a second module 1 is built; how many of its grammar types the first module 1 had
            db.run("INSERT INTO sessions (id,kind,learner,started,subject) VALUES (?,?,?,?,?)",
                   secrets.token_urlsafe(12), "mock", learner, api_tests.now(), "rw")
            again = api_tests.fresh_module(learner, "module1", False, "rw")
            first = {f["code"] for f in both[0]}
            resit.append(sum(by_id[_rw_id(q["key"], q["seed"])]["code"] in first
                             for q in again if q["topic"] in sec))
    out(f"  {n} sections built in {time.time() - t0:.0f}s (module 1 + module 2, 7 grammar questions each)")
    if resit:
        out(f"  a second Test-day sitting's module 1 shares {sum(resit) / len(resit):.2f} of 7 grammar types with the"
            f" first's ({len(resit)} learners; 7 = the same types again)")
    return {"resit_shared_types": sum(resit) / len(resit) if resit else None,"served": served, "served_section": served_sec, "compos": compos, "compos_section": compos_sec,
            "m2_vs_m1": {k: v / n for k, v in m2_vs_m1.items()}, "runs": runs, "halves": halves, "mix": mix}


def overlap_baseline(halves, bank: dict, rng: random.Random) -> dict:
    """Module 2's grammar questions sharing a value with module 1's, when both are drawn at random."""
    got = Counter()
    for m1, m2 in halves:
        a = [rng.choice(bank[st]) for st in m1]
        b = [rng.choice(bank[st]) for st in m2]
        for k in ("code", "rule", "optset"):
            first = {f[k] for f in a if f[k] is not None}
            got[k] += sum(f[k] in first for f in b)
    return {k: v / len(halves) for k, v in got.items()}


def served_mix(mix: Counter, feats: dict, out=print) -> dict:
    """Share of each rule among served grammar questions, beside the bank's and the official share."""
    res = {}
    for skill in SKILLS:
        mine, cb = feats[skill]
        served = {k[1]: v for k, v in mix.items() if k[0] == skill and not k[1].startswith("code:")}
        n, nb, nc = sum(served.values()), len(mine), len(cb)
        if not n:
            continue
        bank_c, cb_c = Counter(f["rule"] for f in mine), Counter(f["rule"] for f in cb)
        out(f"    {SHORT[skill]} rule share served / our bank / official: " + "; ".join(
            f"{r} {served.get(r, 0) / n:.0%}/{bank_c[r] / nb:.0%}/{cb_c[r] / nc:.0%}"
            for r in sorted(set(bank_c) | set(cb_c), key=lambda r: -cb_c[r])))
        codes = {k[1][5:]: v for k, v in mix.items() if k[0] == skill and k[1].startswith("code:")}
        code_bank = Counter(f["code"] for f in mine)
        per_item = sorted(((v / code_bank[c], c) for c, v in codes.items()), reverse=True)
        out(f"    {SHORT[skill]} served per bank item, highest / lowest template: "
            + ", ".join(f"{c} {x:.2f}" for x, c in per_item[:3]) + " ... "
            + ", ".join(f"{c} {x:.2f}" for x, c in per_item[-3:]))
        res[skill] = {"served": served, "per_item": per_item}
    return res


def simulate_papers(n: int, out=print) -> dict:
    """The weekly R&W paper's slots (papers._build, one Builder for all three forms): how many of
    module 2's grammar slots name a template module 1's grammar slots already used."""
    from server import papers
    sec = ("rw_boundaries.", "rw_form_structure_and_sense.")
    same = Counter()
    for i in range(n):
        built = papers._build(f"paper:sim{i}:{secrets.token_hex(3)}:rw", "rw")["sections"][0]
        m1 = {k for k, *_ in built["module1"] if k.startswith(sec)}
        for form in ("module2_lower", "module2_upper"):
            m2 = [k for k, *_ in built[form] if k.startswith(sec)]
            same[form] += sum(k in m1 for k in m2)
    res = {form: v / n for form, v in same.items()}
    out(f"  weekly paper slots ({n} builds): module 2 grammar slots on a module 1 template: "
        + ", ".join(f"{f} {v:.2f} of 7" for f, v in res.items()))
    return res


P_RIGHT = {"easy": .85, "medium": .70, "hard": .50}


def simulate_practice(scopes: dict, learners: int, sets_each: int, by_id: dict, rng: random.Random, out=print) -> dict:
    from server import db, drill
    res = {}
    for name, topics in scopes.items():
        allq, sched, compos, compos_s, design = Tally(), Tally(), [], [], Counter()
        by_index = defaultdict(Tally)
        mix = Counter()
        t0 = time.time()
        for _ in range(learners):
            learner = "sim" + secrets.token_hex(6)
            db.ensure_learner(learner)
            for set_no in range(sets_each):
                sid = drill.create(learner, {"topics": topics, "count": 10, "source": "map"})
                feats, flags = [], []
                for _step in range(30):
                    row = db.one("SELECT * FROM sessions WHERE id=?", sid)
                    served = json.loads(row["questions"])
                    cur = served[-1] if served else None
                    if cur and cur.get("kind", "question") == "question" and cur["id"] not in json.loads(row["answers"] or "{}"):
                        right = rng.random() < P_RIGHT.get(cur["difficulty"], .7)
                        good = "ABCD".index(cur["answer"])
                        given = good if right else rng.choice([x for x in range(4) if x != good])
                        drill.answer(row, cur["id"], given, 40000)
                    row = db.one("SELECT * FROM sessions WHERE id=?", sid)
                    r = drill.next_question(row)
                    if r.get("done"):
                        break
                row = db.one("SELECT * FROM sessions WHERE id=?", sid)
                for q in json.loads(row["questions"]):
                    if q.get("kind", "question") != "question" or not q.get("text"):
                        continue
                    f = by_id.get(_rw_id(q["key"], q["seed"]))
                    if f is None:
                        continue
                    feats.append(f)
                    kind = (q.get("why") or {}).get("kind")
                    flags.append(kind in ("repair", "mistake") or bool(q.get("repair")))
                    design[kind or "none"] += 1
                feats10 = feats[:10]
                allq.add(feats10)
                by_index[set_no].add([f for f, d in zip(feats10, flags[:10]) if not d])
                sched.add([f for f, d in zip(feats10, flags[:10]) if not d])
                for f, d in zip(feats10, flags[:10]):
                    if not d and set_no:
                        mix[(f["skill"], f["rule"])] += 1
                        mix[(f["skill"], "code:" + f["code"])] += 1
                compos.append([(f["skill"], f["tier"]) for f in feats10])
                compos_s.append([(f["skill"], f["tier"]) for f, d in zip(feats10, flags[:10]) if not d])
        out(f"  practice '{name}': {learners} learners x {sets_each} sets of 10 in {time.time() - t0:.0f}s;"
            f" slot reasons {dict(design.most_common())}")
        res[name] = {"all": allq, "scheduler": sched, "compos": compos, "compos_s": compos_s, "by_index": by_index, "mix": mix}
    return res


# ------------------------------------------------------------------ main


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--bank-only", action="store_true", help="bank tables only, no simulation")
    ap.add_argument("--modules", type=int, default=100, help="R&W sections to build (default 100)")
    ap.add_argument("--learners", type=int, default=20, help="practice learners per scope (default 20)")
    ap.add_argument("--sets", type=int, default=2, help="consecutive 10-question sets per learner (default 2)")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--json", help="write the numbers to this file")
    args = ap.parse_args()
    rng = random.Random(args.seed)
    print("Standard English Conventions diversity (tools/sec_diversity.py)")
    print("\nPART A. THE BANK (ours vs official College Board items, same yardstick)")
    bank, feats = bank_report()
    result = {"bank": bank}
    if args.bank_only:
        if args.json:
            json.dump(result, open(args.json, "w"), indent=1, default=str)
        return 0

    by_id = {f["id"]: f for skill in SKILLS for f in feats[skill][0]}
    ours_bank = defaultdict(list)
    cb_bank = defaultdict(list)
    for skill in SKILLS:
        for f in feats[skill][0]:
            ours_bank[(skill, f["tier"])].append(f)
        for f in feats[skill][1]:
            cb_bank[(skill, f["tier"])].append(f)

    from server import blueprint
    if hasattr(blueprint, "rw_floored"):
        floored = blueprint.rw_floored()
        if floored:
            print(f"\nWARNING: {len(floored)} grammar template(s) fall back to the floor weight "
                  f"(blueprint.RW_RULE_FLOOR): their rule family has no share in blueprint.RW_RULE_SHARE: "
                  + ", ".join(floored))
        else:
            print("\n  every grammar template's rule family has an official share (no floor weights)")

    print("\nPART B. WHAT A STUDENT MEETS (in-process builds on a throwaway database)")
    _setup_db()
    mods = simulate_modules(args.modules, by_id, rng)
    cols = [("served", mods["served"]), ("our bank at random", baseline(mods["compos"], ours_bank, rng)),
            ("official at random", baseline(mods["compos"], cb_bank, rng))]
    result["modules"] = print_tallies("ONE MODULE's 7 grammar questions (4 Boundaries + 3 FSS)", cols)
    cols = [("served", mods["served_section"]), ("our bank at random", baseline(mods["compos_section"], ours_bank, rng)),
            ("official at random", baseline(mods["compos_section"], cb_bank, rng))]
    result["sections"] = print_tallies("ONE SECTION's 14 grammar questions (module 1 + module 2)", cols)
    print("    module 2 grammar questions sharing module 1's: " + ", ".join(f"{LABEL[k]} {v:.2f} of 7" for k, v in mods["m2_vs_m1"].items()))
    print("    longest run of one key letter in a module's 7: " + ", ".join(f"{k}: {v}" for k, v in sorted(mods["runs"].items())))
    result["m2_vs_m1"] = mods["m2_vs_m1"]
    result["resit_shared_types"] = mods["resit_shared_types"]
    for name, bank_ in (("our bank at random", ours_bank), ("official at random", cb_bank)):
        base = overlap_baseline(mods["halves"], bank_, rng)
        result[f"m2_vs_m1 {name}"] = base
        print(f"      {name}: " + ", ".join(f"{LABEL[k]} {v:.2f} of 7" for k, v in base.items() if not (k == "code" and name.startswith("official"))))
    result["served_mix"] = served_mix(mods["mix"], feats)
    for name, t in (("served module", mods["served"]),):
        for k in ("rule", "optset", "frame"):
            print(f"    most repeated {LABEL[k]} inside a {name}: " +
                  "; ".join(f"{v[:50]} ({n} modules)" for v, n in t.top[k].most_common(3)))

    result["papers"] = simulate_papers(max(5, args.modules // 10))
    scopes = {"Boundaries": ["rw_boundaries"], "FSS": ["rw_form_structure_and_sense"],
              "both grammar skills": ["rw_boundaries", "rw_form_structure_and_sense"]}
    prac = simulate_practice(scopes, args.learners, args.sets, by_id, rng)
    result["practice"] = {}
    for name, got in prac.items():
        cols = [("served (all)", got["all"]), ("official at random", baseline(got["compos"], cb_bank, rng)),
                ("served (no repairs)", got["scheduler"]),
                ("official, same slots", baseline(got["compos_s"], cb_bank, rng))]
        result["practice"][name] = print_tallies(f"ONE PRACTICE SET of 10, {name}", cols)
        print("    no repairs, by the learner's set number in this scope: " + "; ".join(
            f"set {i + 1}: template {t.row('code')[0]:.0%}/{t.row('code')[1]:.2f}, rule {t.row('rule')[1]:.2f},"
            f" distractor set {t.row('optset')[1]:.2f}" for i, t in sorted(got["by_index"].items())))
        if got["mix"]:
            print("    after the first set (no repairs):")
            served_mix(got["mix"], feats)
        for k in ("code", "rule", "optset"):
            print(f"    most repeated {LABEL[k]}: " + "; ".join(f"{v[:50]} ({n} sets)" for v, n in got["all"].top[k].most_common(3)))
    if args.json:
        json.dump(result, open(args.json, "w"), indent=1, default=str)
    return 0


if __name__ == "__main__":
    sys.exit(main())
