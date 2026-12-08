"""Trap audit for the live Reading and Writing bank (meeting 2026-12-07, task 5).

A trap is a wrong option. Each R&W item stores one entry per wrong letter in `distractors`:
`recipe` (the trap's name, feature-ideas B9) and `why_wrong` (the sentence a student reads under
that option after answering, and in the strike hint while the question is still open:
server/drill.py hint() and web/assets/question.js). This script measures, over every live item in
`satbank/rw/*.json`:

  structure   a wrong letter with no entry, an empty recipe or why_wrong, an entry on the key
  names       generic or bare-code names, the same name twice in one item, names outside the
              skill's named-trap vocabulary (section 5 of spec/rw/<skill>.md, as mapped in VOCAB)
  reasons     the same why_wrong twice in one item; a why_wrong that quotes the key or names the
              key letter (it shows in the strike hint before the student answers); a why_wrong
              that quotes another option and not its own (letter swap)
  options     duplicate options; length and shape giveaways against the official items in
              material/rw/cb_api (key longest, key far longer or shorter, key the only option
              with a feature); key letter spread
  rules       Boundaries, Form Structure and Sense and Transitions: a label naming a rule or
              relation the option does not show (a "semicolon" trap with no semicolon)

Read only; it changes nothing.

    PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py                    # every skill, summary
    PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py --skill boundaries  # one skill
    PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py --list leak_key     # every hit of one class
    PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py --unmapped          # names outside the vocabulary
    PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py --json out.json     # every hit, for tools
    PYTHONPATH=. .venv/bin/python tools/trap_audit_rw.py --sample 15         # the judgement sample (seed fixed)
"""

from __future__ import annotations

import argparse
import glob
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
L4 = "ABCD"
SEED = 20261207
GRAMMAR = {"boundaries", "form_structure_and_sense"}

# ---------------------------------------------------------------------------------------------- vocabulary
# Each skill's named traps, from section 5 of spec/rw/<skill>.md, with the patterns the bank's recipe
# strings use for them (codes such as "(REV)", "OG", "wgrp:" or the archetype's words). First match wins,
# so specific patterns come before broad ones.
VOCAB: dict[str, list[tuple[str, str]]] = {
    "boundaries": [
        ("question error", r"question|inverted|word order|\?"),
        ("comma after the conjunction", r"comma after (the )?(conjunction|but|and|so|yet)|conjunction(,)? then comma|after the conjunction"),
        ("conjunction without comma", r"conjunction without|without (a |the )?comma|no comma before (the )?(conjunction|and|but|so|yet)|bare conjunction"),
        # not in the CB table (it tags these as other archetypes); the bank names a dropped "that" this way
        ("missing required word (bank extension)", r"missing (required |relative )?(word|that|pronoun|relative)|word missing|word dropped|dropped word"),
        ("added word creates the error", r"added (relation )?word|adds? (a |an |the )?(word|which|and|that|it|pronoun|relative|subject)|extra word|inserted word|added (which|and|that|pronoun|subject|relative)"),
        ("misplaced boundary or adverb", r"misplaced|wrong side|glued|opener (attached|joined)|boundary (placed )?(on|in) the wrong|adverb (on|with) the wrong|wrong placement"),
        ("logic-wrong adverb placement", r"logic|meaning of the adverb|adverb placement"),
        ("comma splice", r"splice"),
        ("fused sentence", r"fused|run-?on|no (mark|punctuation) between (the )?(two )?(independent |main )?clauses"),
        ("mismatched pair", r"mismatch|unmatched|mixed pair|pair (of )?different"),
        ("series error", r"series|list|nesting|nested|wrong level|levels mixed"),
        ("missing required mark", r"missing|omit|unclosed|no closing|lacks|without the|no (comma|mark)"),
        ("commas around a restrictive element", r"(?<!non)restrictive|essential"),
        ("stray dash", r"stray dash|lone dash|single dash|dash"),
        ("semicolon with a non-clause", r"semicolon"),
        ("colon in the wrong place", r"colon"),
        ("period leaves a fragment", r"period|fragment|full stop"),
        ("comma intrudes into a unit", r"intrud|comma (between|before|after|splits|separat|inside|within)|separates|splits|interrupts|nonrestrictive"),
    ],
    "central_ideas_and_details": [
        ("literal or tonal misreading", r"literal|tonal|tone|feeling|misread|\(lit\)|surface reading"),
        ("invented comparison", r"comparison|compar|rank"),
        ("overstated", r"overstat|overreach|exaggerat|too strong|absolute"),
        ("too broad", r"too broad|broad|overgeneral|general"),
        ("true but not the answer", r"one example|true but|true detail|narrow|real detail|does not answer|not the (main|central|answer)|minor detail|partial|half"),
        ("twisted detail", r"\((twi|att|mix)\)|attribut|credited|wrong (object|thing|case)|revises the wrong|twist|swap|recombin|wrong (link|mechanism|relation|agent|entity|direction|cause)|mixe?d? up|confus|distort"),
        ("contradicts the text", r"\(con\)|contradict|revers|opposite|negat|denies|expectation the text rejects|view the text rejects|keeps the earlier|affirms the (earlier|view)|converse|undercuts"),
        ("plausible but unsupported", r"unsupported|plausible|invent|speculat|unstated|not (in|supported)|outside|off-topic|irrelevant|never takes up|never asks|unaddressed|not addressed|does not tell|wrong conclusion|wrong sequence"),
    ],
    "command_of_evidence": [
        ("wrong direction", r"wdir|revers|wrong direction|flip|inverted"),
        ("wrong group", r"wrong pair|wrong entities|wgrp|wrong (row|column|group|series|bar|year|line|cell|region|entity|condition|category|line)|neighbo(u)?ring|another row|other (row|series|group)"),
        ("outside the data", r"outs\b|outside( the)? (data|display|graph|table)|not in the (data|table|graph)"),
        ("inaccurate reading", r"second[- ]highest|middle value|smallest|small bar|wrong peak|sameness|no change|swapped values|wrong size|number from elsewhere|threshold|inacc|inaccurate|false reading|misplaced value|wrong extreme|wrong threshold|misread|false (clause|value|claim)|compound with one false|second-largest|wrong value"),
        ("partial or cherry-picked", r"no comparison|one series only|single condition|control only|part\b|partial|cherry|single (point|year|value)|one (group|year|point)|endpoints|insufficient|only one"),
        ("accurate but irrelevant", r"irrel|irrelevant|accurate|true data|wrong measure|levels instead|wrong comparison|filter|true but"),
        ("half-match", r"half"),
        ("keyword lure", r"lure|keyword|word echo|echo|shares a word"),
        ("wrong subject", r"subj|wrong (subject|speaker|entity|time|character|holder)|same speaker"),
        ("opposite", r"opp\b|opp:|opposite|weaken|contra|rival|undercut|counter|cuts against|wrong stance|opposite stance"),
        ("consistent with both (logical trap)", r"trap|both (explanations|views|hypotheses|accounts)|consistent with|confound|logical"),
        ("off-target", r"near(by)?[ -]|near-miss|near miss|wrong (emotion|attitude|trait|object|feature|place)|off\b|off-target|off target|other variable|different variable|on topic|topic|gen\b|general|context|restat|vague"),
    ],
    "cross_text_connections": [
        ("D10 understatement", r"\bd10\b|understat"),
        ("D1 unaddressed add-on", r"\bd1\b|add-on|unaddressed"),
        ("D2 wrong side", r"\bd2\b|wrong side|reversal|revers"),
        ("D3 twisted detail", r"\bd3\b|twisted|misassigned"),
        ("D4 one text only", r"\bd4\b|one text only"),
        ("D5 overstatement", r"\bd5\b|overstat"),
        ("D6 right verdict, wrong reason", r"\bd6\b|wrong reason"),
        ("D7 half right", r"\bd7\b|half right"),
        ("D8 wrong target or dimension", r"\bd8\b|wrong (target|dimension)"),
        ("D9 generic academic move", r"\bd9\b|generic"),
    ],
    "form_structure_and_sense": [
        ("dangling: wrong noun as subject", r"^w\b|^w:|\(w\)|wrong noun|wrong subject|dangl|wrong (head|referent noun)|wrong agent|wrong word as subject"),
        ("dangling: nominalised subject", r"^n\b|^n:|\(n\)|nominali"),
        ("dangling: expletive opener", r"^e\b|^e:|\(e\)|expletive|it was|there (are|is|was|were)"),
        ("dangling: agent buried in a possessive", r"^p\b|^p:|\(p\)|agent buried|buried"),
        ("it's for its / contraction", r"contraction|it’s|it's|they’re|they're|who’s|you’re"),
        ("missing apostrophe", r"missing apostrophe|no apostrophe|apostrophe missing|omits? the apostrophe|without (an |the )?apostrophe|^plain plurals?$|plain plurals? in both|plain plurals? (where|for)"),
        ("needless apostrophe", r"needless apostrophe|apostrophe on (a|the) plain|plain plural|unneeded apostrophe|extra apostrophe|apostrophe where"),
        ("wrong possessor number", r"joint possession|individual possession|both slots|possessor number|possessive number|wrong possessor|plural possess|singular possess|’s for|apostrophe (after|before|placement|on the wrong)|wrong (apostrophe|possessive)"),
        ("dangling: passive leaves wrong subject", r"passive"),
        ("dangling: subordinate clause first", r"adverbial placed first|subordinate|clause (placed )?first|dependent clause"),
        ("comma splice via pronoun + verb", r"splice|pronoun \+ (finite )?verb|independent clause"),
        ("finite where nonfinite needed", r"finite where (a )?nonfinite|finite verb where|finite (verb|form) (in|for) a (nonfinite|modifier|phrase)|finite instead|^finite"),
        ("nonfinite where finite needed", r"relative clause|to have \+|nonfinite|non-finite|-ing|to \+ base|having|participle (where|for|instead)|infinitive|gerund|no finite|fragment"),
        ("pronoun: right number, wrong kind", r"wrong kind|indefinite|distributive|“each”|“both”"),
        ("wrong number pronoun", r"pronoun|antecedent|their|it for|they for|its for|wrong person|demonstrative|referent"),
        ("subject-verb number", r"number|singular|plural|agreement|agree"),
        ("tense: future", r"future|will\b"),
        ("tense: progressive", r"progressive"),
        ("tense: past perfect", r"past perfect|had \+"),
        ("tense: simple past", r"simple past|past (where|for|instead)|past tense"),
        ("tense: present or present perfect", r"present|perfect"),
        ("tense: conditional or compound", r"conditional|would|exotic compound|compound tense|modal"),
        ("tense: wrong time frame", r"tense|time frame|timeline|sequence"),
        ("wrong verb form", r"verb form|form|base|bare|wrong (verb|word)|mood|voice|parallel|compound"),
    ],
    "inferences": [
        ("REP true but not the step", r"\brep\b|true but"),
        ("POL polarity trap", r"\bpol\b|polarity"),
        ("PART half the evidence", r"\bpart\b|half the evidence|half|partial"),
        ("ECHO detail echo", r"\becho\b"),
        ("REC recommendation", r"\brec\b|recommend"),
        ("FUT speculative future", r"\bfut\b|future|predict"),
        ("VAR wrong variable", r"\bvar\b|variable"),
        ("MIX swap", r"\bmix\b|swap|mixed"),
        ("CMP unsupported comparison", r"\bcmp\b|comparison"),
        ("CAUSE rival mechanism", r"\bcause\b|rival|mechanism|motive|explanation"),
        ("EXT overreach", r"\bext\b|overreach|overstat|too strong|absolute"),
        ("REV reversal", r"\brev\b|revers|contradict|opposite"),
        ("OUT off-topic claim", r"\bout\b|off-topic|unsupported|outside|irrelevant|new (claim|topic)"),
    ],
    "rhetorical_synthesis": [
        ("NOQ quotation goal missed", r"^noq|\bnoq\b|quotation|quote"),
        ("LIST relation not stated", r"^list|\blist\b"),
        ("AUD audience mismatch", r"^aud|\baud\b|audience"),
        ("VAGUE empty version of the goal", r"^vague|\bvague\b"),
        ("REL wrong relation", r"^rel|\brel\b|wrong relation|similarity instead|difference instead"),
        ("OPP opposite quality", r"^opp|\bopp\b"),
        ("FALSE misreading of the notes", r"^false|\bfalse\b|revers|misstat|overstat|conflat|inaccurate"),
        ("PART partial", r"^part|\bpart\b|partial|one side|only part"),
        ("OG serves another goal", r"^og|\bog\b|another goal|off-goal|other goal|wrong goal"),
    ],
    "text_structure_and_purpose": [
        ("ORDER wrong order", r"\border\b|wrong order|sequence reversed"),
        ("SWAP misattribution", r"\bswap\b|misattribut|wrong (holder|speaker|target|character)"),
        ("LIT word or image hook", r"\blit\b|hook|literal"),
        ("STANCE wrong stance or speech act", r"\bstance\b|stance"),
        ("BROAD overreach", r"\bbroad\b|overreach|overstat|too broad"),
        ("PART partial", r"\bpart\b|partial|neighbo(u)?r|only (one|the first)|one sentence"),
        ("REL wrong relation or label", r"wrong referent|\(mix\)|\brel\b|wrong (relation|label|function|role|job)|relation|label"),
        ("REV reversal", r"\brev\b|revers|opposite|contradict"),
        ("INV off-text invention", r"\bunsup\b|unsupported|wrong cause|\binv\b|invent|off-text|wholly wrong|wrong template|later (part|move)|first (part|move|clause|half|two|moves)|moves? \d|later-move|true first|right study"),
    ],
    "transitions": [
        ("premature summary", r"summary|conclusion|in sum"),
        ("phantom sequence or wrong time", r"sequence|time|wrong place|simultane|ordinal|order"),
        ("additive decoy", r"additive|addition"),
        ("false parallel", r"parallel|similar"),
        ("unearned cause", r"cause|causal|result|purpose"),
        ("wrong grain", r"grain|example|restatement|specification|emphasis"),
        ("false opposition", r"opposition|contrast|concession|dismissive|replacement|adversative"),
    ],
    "words_in_context": [
        ("SENSE another sense of the word", r"\bsense\b|another sense|other sense"),
        ("ANT reversal", r"\bant\b|revers|antonym|opposite"),
        ("CONNOT wrong nuance, degree or agent", r"\bconnot\b|nuance|near miss|degree|connotation"),
        ("ASSOC topic echo", r"\bassoc\b|topic echo|echo"),
        ("HALF half the clue", r"\bhalf\b|half the clue"),
        ("UNSUP plausible but unsupported", r"\bunsup\b|unsupported|plausible"),
    ],
}

GENERIC = re.compile(r"^(wrong|incorrect|distractor|other|misc|error|trap|not supported|unsupported|"
                     r"wrong answer|bad|n/?a|none|x|-|\?)$")


def canon(slug: str, recipe: str, template: str = "") -> str | None:
    r = recipe.strip().lower().replace("'", "’") if slug != "form_structure_and_sense" else recipe.strip().lower()
    if slug == "form_structure_and_sense" and template.startswith("R5") and re.search(r"number", r):
        return "wrong number pronoun"                # R5 is the pronoun family: its number traps are pronouns
    if slug == "form_structure_and_sense" and template.startswith("R1") and re.match(r"wrong number", r):
        return "subject-verb number"
    if slug == "form_structure_and_sense":
        # "present simple where past perfect is needed" names the trap's own form first
        head = re.split(r" (?:where|when|for|instead of|in place of|rather than) ", r, maxsplit=1)[0]
        if head != r:
            c = canon("_fss_head", head)
            if c:
                return c
    for name, pat in VOCAB.get(slug if slug != "_fss_head" else "form_structure_and_sense", []):
        if re.search(pat, r):
            return name
    return None


CODES = {f"d{i}" for i in range(1, 11)} | {"og", "part", "false", "rel", "aud", "vague", "noq", "list", "opp", "inacc", "irrel",
                                           "wgrp", "wdir", "half", "off", "subj", "lure", "outs", "trap", "contra", "gen",
                                           "inv", "rev", "lit", "stance", "broad", "swap", "order", "ant", "sense", "connot",
                                           "assoc", "unsup", "cmp", "ext", "mix", "cause", "var", "fut", "echo", "rec", "pol",
                                           "rep", "out", "w", "n", "e", "p"}


def bare(name: str) -> str:
    """A name without its archetype code: "reversal (REV)", "D3 twisted detail", "OG: x" -> the words."""
    r = name.strip().lower()
    r = re.sub(r"\s*\(([a-z0-9]{1,6})\)$", lambda m: "" if m.group(1) in CODES else m.group(0), r)
    m = re.match(r"^([a-z0-9]{1,6})[:\s]+(?=\S)", r)
    if m and m.group(1) in CODES:
        r = r[m.end():]
    return r.strip(" :")


def exact_name(slug: str, recipe: str) -> bool:
    """Is the name one of the vocabulary's archetype names, word for word (codes aside)?"""
    names = {bare(n) for n, _ in VOCAB.get(slug, [])}
    return bare(recipe) in names


# ---------------------------------------------------------------------------------------------- loading
def load(skill: str | None = None) -> list[tuple[str, str, dict]]:
    """(slug, file, item) for every live item: satbank/topics/rw.py serves every satbank/rw/*.json."""
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "satbank/rw/*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        if skill and d["slug"] != skill:
            continue
        out += [(d["slug"], os.path.basename(p), it) for it in d["items"]]
    return out


def load_cb(skill: str | None = None) -> dict[str, list[dict]]:
    out = {}
    for p in sorted(glob.glob(os.path.join(ROOT, "material/rw/cb_api/*.json"))):
        slug = os.path.basename(p)[:-5]
        if skill and slug != skill:
            continue
        out[slug] = [i for i in json.load(open(p, encoding="utf-8"))["items"]
                     if len(i.get("options") or []) == 4 and i.get("answer_letter") in L4]
    return out


# ---------------------------------------------------------------------------------------------- text helpers
def norm(s: str) -> str:
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"').replace("<u>", "").replace("</u>", "")
    return re.sub(r"\s+", " ", s).strip().lower()


def toks(s: str) -> list[str]:
    return re.findall(r"[a-z0-9']+", norm(s))


def grams(s: str, n: int) -> set[tuple[str, ...]]:
    w = toks(s)
    return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}


def quoted(text: str) -> list[str]:
    return [norm(q).strip(" ,.;:") for q in re.findall(r"“([^”]{1,200})”", text)]


# ---------------------------------------------------------------------------------------------- shape features
HEDGE = r"\b(likely|may|might|could(?! not)|partly|in part|probably|possibly|perhaps|tends? to|suggests?|appears? to|seems? to|some of)\b"
ABSOLUTE = r"\b(all|always|never|only|none|every|entirely|completely|must|any|no one|solely|exclusively)\b"
NEG = r"\b(not|no|never|cannot|without|n't)\b|n’t"
FEATURES = {
    "digit": lambda o: bool(re.search(r"\d", o)),
    "quote": lambda o: "“" in o or '"' in o,
    "semicolon": lambda o: ";" in o,
    "colon": lambda o: ":" in o,
    "dash": lambda o: "\u2014" in o or "\u2013" in o,
    "paren": lambda o: "(" in o,
    "comma": lambda o: "," in o,
    "hedge": lambda o: bool(re.search(HEDGE, o.lower())),
    "absolute": lambda o: bool(re.search(ABSOLUTE, o.lower())),
    "negation": lambda o: bool(re.search(NEG, o.lower())),
}


def odd_features(opts: list[str], k: int) -> list[str]:
    """Features the key alone has, or alone lacks, among the four options."""
    out = []
    for name, f in FEATURES.items():
        v = [f(o) for o in opts]
        others = [v[i] for i in range(4) if i != k]
        if v[k] and not any(others):
            out.append("only key has " + name)
        elif not v[k] and all(others):
            out.append("only key lacks " + name)
    firsts = [(toks(o) or [""])[0] for o in opts]
    tf = {firsts[i] for i in range(4) if i != k}
    if len(tf) == 1 and firsts[k] not in tf:
        out.append("key alone breaks the shared first word")
    return out


def shape(opts: list[str], k: int) -> dict:
    ln = [len(o) for o in opts]
    traps = [ln[i] for i in range(4) if i != k]
    return {"longest": ln[k] == max(ln), "strict_longest": ln[k] > max(traps), "shortest": ln[k] == min(ln),
            "far_longer": ln[k] >= 1.25 * max(traps) and ln[k] - max(traps) >= 12,
            "far_shorter": ln[k] <= 0.8 * min(traps) and min(traps) - ln[k] >= 12,
            "odd": odd_features(opts, k)}


# ---------------------------------------------------------------------------------------------- rule checks
MARKS = {";": "semicolon", ":": "colon", ".": "period", "\u2014": "dash", "\u2013": "dash", ",": "comma", "?": "question mark",
         "(": "opening parenthesis", ")": "closing parenthesis"}
CONJ = r"\b(and|but|or|so|yet|for|nor)\b"


def marks_of(o: str) -> Counter:
    s = re.sub(r"(?<=\d)[.,](?=\d)", "", o)            # 1.5, 10,000
    s = re.sub(r"\b(?:[A-Z]\.){1,3}", "", s)           # initials, U.S.
    s = re.sub(r"\b(Dr|Mr|Mrs|Ms|St|Jr|Sr|vs|ca|e\.g|i\.e)\.", "", s)
    return Counter(MARKS[c] for c in s if c in MARKS)


def boundaries_rule(cname: str, opt: str, key: str) -> str | None:
    m, km = marks_of(opt), marks_of(key)
    ow, kw = toks(opt), toks(key)
    need = {"semicolon with a non-clause": "semicolon", "colon in the wrong place": "colon",
            "stray dash": "dash", "comma intrudes into a unit": "comma", "commas around a restrictive element": "comma",
            "comma after the conjunction": "comma"}      # a splice can come from a comma in the passage
    if cname in need and not m[need[cname]]:
        return f"named {cname!r} but the option has no {need[cname]}"
    if cname == "period leaves a fragment" and not (m["period"] or m["question mark"]):
        return "named a period fragment but the option has no period"
    if cname == "question error" and not m["question mark"] and not m["period"] and ow == kw:
        return "named a question error but the option differs from the key in neither end mark nor word order"
    if cname == "fused sentence" and (m["period"] or m["semicolon"] or m["colon"] or m["dash"]):
        return "named a fused sentence but the option has a strong mark"
    if cname == "conjunction without comma":
        if not re.search(CONJ, opt.lower()):
            return "named a conjunction without comma but the option has no coordinating conjunction"
        if re.search(r",\s*" + CONJ, opt.lower()):
            return "named a conjunction without comma but the option has a comma before the conjunction"
    if cname == "added word creates the error" and set(ow) <= set(kw):
        return "named an added word but the option adds no word to the key"
    if cname == "missing required mark" and all(m[x] >= km[x] for x in km):
        return "named a missing mark but the option has every mark the key has"
    if cname == "missing required word (bank extension)" and set(kw) <= set(ow):
        return "named a missing word but the option has every word the key has"
    return None


SING_AUX = {"is", "was", "has", "does"}
PLUR_AUX = {"are", "were", "have", "do"}
TENSE_NEED = {"tense: future": r"\b(will|shall|going to)\b", "tense: progressive": r"\b(is|are|was|were|be|been|being)\b(\s+\w+)?\s+\w+ing\b",
              "tense: past perfect": r"\bhad\b", "tense: conditional or compound": r"\b(would|could|might|will have|had been|should)\b"}
APOS = "’'"


def number_of(o: str) -> str | None:
    w = toks(o)
    if any(x in SING_AUX for x in w):
        return "sing" if not any(x in PLUR_AUX for x in w) else None
    if any(x in PLUR_AUX for x in w):
        return "plur"
    return None


def fss_rule(cname: str, recipe: str, opt: str, key: str) -> str | None:
    lo = opt.lower()
    if cname == "needless apostrophe" and not any(c in opt for c in APOS):
        return "named a needless apostrophe but the option has no apostrophe"
    if cname == "missing apostrophe":
        kpos = {re.sub("[’']", "", w) for w in re.findall(r"\w+[’']\w*", key)}
        plain = set(re.findall(r"\b\w+\b(?![’'])", opt))
        def stem(w: str) -> str:
            w = w.lower()
            w = w[:-3] + "y" if w.endswith("ies") else w[:-1] if w.endswith("s") else w
            return w.rstrip("e")
        if kpos and not any(stem(w) == stem(o) for w in kpos for o in plain):
            return "named a missing apostrophe but every possessive in the key keeps its apostrophe in the option"
    if cname == "wrong possessor number" and not any(c in opt for c in APOS):
        return "named a possessor-number error but the option has no apostrophe"
    if cname == "it's for its / contraction" and not re.search(r"\b(it|they|who|you)[’']", lo):
        return "named a contraction but the option has none"
    if cname in TENSE_NEED and not re.search(TENSE_NEED[cname], lo):
        return f"named {cname!r} but the option shows no such form"
    if cname == "subject-verb number":
        a, b = number_of(opt), number_of(key)
        if a and b and a == b and toks(opt)[:1] != toks(key)[:1]:
            pass                                      # different verbs, same aux number: inconclusive
        elif a and b and a == b:
            return f"named a number error but option and key both read {a}ular/plural ({a})"
    if cname == "nonfinite where finite needed":
        r = recipe.lower()
        if ("-ing" in r or " ing" in r) and not re.search(r"\w+ing\b", lo):
            return "named an -ing form but the option has none"
        if "to + base" in r and not re.search(r"\bto\b", lo):
            return "named to + base but the option has no 'to'"
        if "having" in r and "having" not in lo:
            return "named having + participle but the option has no 'having'"
    return None


def transitions_rule(cname: str, opt: str) -> str | None:
    import rw_options
    rel = rw_options.relations().get(rw_options.connective(opt))
    want = {"false parallel": {"similarity"}, "unearned cause": {"cause", "purpose", "appropriateness"},
            "wrong grain": {"example", "restatement", "specification", "emphasis"},
            "additive decoy": {"addition", "alternative"}, "false opposition": {"contrast", "concession"},
            "premature summary": {"conclusion"}, "phantom sequence or wrong time": {"sequence", "time", "place"}}
    if rel and cname in want and rel not in want[cname]:
        return f"named {cname!r} but {opt.strip()!r} is a {rel} connective"
    return None


CTC_POS = {"reasonable", "valid", "consistent", "expected", "unsurprising", "plausible", "justified", "sound", "compelling",
           "convincing", "correct", "accurate", "predictable", "supportive"}
CTC_NEG = {"misguided", "unfair", "flawed", "mistaken", "incorrect", "unjustified", "surprising", "puzzling", "unusual",
           "inconsistent", "outdated", "premature", "overstated", "exaggerated", "questionable", "problematic", "unconvincing",
           "implausible", "unexpected", "incomplete", "limited", "oversimplified", "naive", "unwarranted", "remarkable", "unremarkable"}


def ctc_verdict(o: str) -> str | None:
    """The polarity of an "As <verdict>, because ..." option, where the word is unambiguous."""
    m = re.match(r"(?:As|By)\s+(?:an?\s+)?(\w+)", o)
    w = m.group(1).lower() if m else ""
    return "pos" if w in CTC_POS else "neg" if w in CTC_NEG else None


def ctc_rule(rec: str, opt: str, key: str) -> str | None:
    """D6 is "right verdict, wrong reason": the trap's verdict word must point the same way as the key's."""
    if not re.search(r"\bd6\b", rec.lower()):
        return None
    a, b = ctc_verdict(opt), ctc_verdict(key)
    if a and b and a != b:
        return f"named D6 (right verdict, wrong reason) but the option's verdict ({opt.split(',')[0]}) opposes the key's ({key.split(',')[0]})"
    return None


def rule_check(slug: str, it: dict, L: str, rec: str) -> str | None:
    """A label whose rule the option does not show. A compound label ("comma intrudes; missing partner")
    passes when any of its parts fits the option."""
    opts, k = it["options"], L4.index(it["answer_letter"])
    opt = opts[L4.index(L)]
    if slug == "cross_text_connections":
        if re.search(r"\bd6\b", rec.lower()) and ctc_verdict(opt) and ctc_verdict(opts[k]):
            RULE_CHECKED[slug] += 1
        return ctc_rule(rec, opt, opts[k])
    parts = [p.strip() for p in re.split(r";| \+ | plus | / |,? and (?=needless|missing|misplaced|wrong|apostrophe)|, (?=needless|missing|misplaced)", rec) if p.strip()] or [rec]
    if len(parts) > 1:
        parts = [rec] + parts
    first = None
    cs = [canon(slug, part, it.get("template", "")) for part in parts]
    if any(c in CHECKABLE[slug] for c in cs):
        RULE_CHECKED[slug] += 1
    for part, c in zip(parts, cs):
        if c is None or c not in CHECKABLE[slug]:
            continue
        if slug == "boundaries":
            if c == "missing required mark" and re.search(r"partner|closing|pair|unclosed|inner|outer|level", part.lower()):
                return None
            b = boundaries_rule(c, opt, opts[k])
        elif slug == "form_structure_and_sense":
            b = fss_rule(c, part, opt, opts[k])
        else:
            b = transitions_rule(c, opt)
        if b is None:
            return None
        first = first or b
    return first


PRESCRIBE = re.compile(r"\b(is|are) (needed|required)\b|\brequires? (a|an|the)\b|\bneeds? (a|an|the|to)\b|\bcalls? for\b|"
                       r"\bshould (be|use|have|take|end)\b|\bmust (be|use|have|take|end)\b|\binstead,? (a|an|the)\b", re.I)
READING_SK = {"central_ideas_and_details", "inferences", "command_of_evidence", "cross_text_connections",
              "text_structure_and_purpose", "rhetorical_synthesis"}
PLAIN_WORDS = {"there", "here", "still", "then", "yet", "so", "also", "now", "again", "too"}   # ordinary in any reason
RULE_CHECKED: Counter = Counter()          # traps whose label has a mechanical rule check, by skill
CHECKABLE = {
    "boundaries": {"semicolon with a non-clause", "colon in the wrong place", "stray dash", "comma intrudes into a unit",
                   "commas around a restrictive element", "comma after the conjunction", "period leaves a fragment",
                   "question error", "fused sentence", "conjunction without comma", "added word creates the error",
                   "missing required mark", "missing required word (bank extension)"},
    "form_structure_and_sense": {"needless apostrophe", "missing apostrophe", "wrong possessor number",
                                 "it's for its / contraction", "tense: future", "tense: progressive", "tense: past perfect",
                                 "tense: conditional or compound", "subject-verb number", "nonfinite where finite needed"},
    "transitions": {"false parallel", "unearned cause", "wrong grain", "additive decoy", "false opposition",
                    "premature summary", "phantom sequence or wrong time"},
}


# ---------------------------------------------------------------------------------------------- per item
CLASSES = {
    # class: (group, what it means, how it is fixed)
    "missing_entry": ("structure", "a wrong letter has no distractor entry", "hand: write the trap"),
    "empty_recipe": ("structure", "a trap with an empty name", "auto: name from why_wrong, then check"),
    "empty_why": ("structure", "a trap with an empty why_wrong", "hand: write the reason"),
    "key_entry": ("structure", "a distractor entry on the key letter", "auto: drop the entry"),
    "generic_name": ("names", "a name that says nothing (wrong, other, trap)", "auto relabel"),
    "code_only_name": ("names", "a bare code with no words (inv, og, inacc)", "auto relabel to the vocabulary name"),
    "dup_name": ("names", "two traps in one item with the same exact name", "info / auto relabel to a sub-name"),
    "dup_archetype3": ("names", "all three traps share one archetype", "info (CB does it in a few items)"),
    "off_vocab": ("names", "name outside the skill's trap vocabulary", "auto relabel (map) or hand"),
    "dup_why": ("reasons", "two traps in one item with the same why_wrong", "hand"),
    "leak_key_quote": ("reasons", "why_wrong quotes the key option", "hand rewrite of why_wrong"),
    "leak_key_letter": ("reasons", "why_wrong names the key letter or 'the correct answer'", "hand rewrite of why_wrong"),
    "leak_key_word": ("reasons", "why_wrong names the key connective or word outright (unquoted)", "hand rewrite of why_wrong"),
    "leak_key_echo": ("reasons", "why_wrong shares a 6-word run with the key not in passage or own option", "hand check"),
    "why_other_option": ("reasons", "why_wrong quotes another option and not its own (letter swap?)", "auto swap or hand"),
    "hint_prescribes": ("reasons", "grammar why_wrong prescribes the fix ('a comma is needed'), which names the key in the strike hint", "hand rewrite of why_wrong"),
    "key_only_hedge": ("options", "the key alone hedges (likely, may, some...), a reading-skill tell", "hand rewrite of options"),
    "key_only_negation": ("options", "the key alone has a negation", "hand rewrite of options"),
    "key_breaks_first_word": ("options", "the three traps share a first word the key lacks", "hand rewrite of options"),
    "dup_option": ("options", "two options the same (ignoring case and spacing)", "hand rewrite of an option"),
    "far_longer": ("options", "key at least 25% (12+ chars) longer than every trap", "hand rewrite of options"),
    "far_shorter": ("options", "key at least 20% (12+ chars) shorter than every trap", "hand rewrite of options"),
    "rule_mismatch": ("rules", "label names a rule or relation the option does not show", "auto relabel or hand"),
}


def audit_item(slug: str, it: dict) -> list[tuple[str, str, str]]:
    """(class, letter or '', detail) for one item."""
    out = []
    opts, key = it.get("options") or [], it.get("answer_letter")
    if len(opts) != 4 or key not in L4:
        return [("missing_entry", "", "item has no 4 options or no key")]
    k = L4.index(key)
    ds = it.get("distractors") or {}
    wrong = [L for L in L4 if L != key]
    if key in ds:
        out.append(("key_entry", key, f"recipe {ds[key].get('recipe')!r}"))
    tab = it.get("table") or {}
    fig = it.get("figure") or {}
    passage = " ".join([it.get("passage", ""), it.get("stem", ""), str(tab.get("title") or ""),
                        " ".join(" ".join(map(str, r)) for r in [tab.get("columns") or [], *(tab.get("rows") or [])]),
                        str(fig.get("description") or ""), str(fig.get("title") or "")])
    pg = grams(passage, 6)
    kg = grams(opts[k], 6)
    names = {}
    for L in wrong:
        d = ds.get(L)
        if not d:
            out.append(("missing_entry", L, "no entry"))
            continue
        rec, why = (d.get("recipe") or "").strip(), (d.get("why_wrong") or "").strip()
        if not rec:
            out.append(("empty_recipe", L, ""))
        if not why:
            out.append(("empty_why", L, ""))
        if rec:
            names[L] = rec
            r = rec.lower()
            if GENERIC.match(r):
                out.append(("generic_name", L, rec))
            elif re.fullmatch(r"[a-z0-9]{1,6}", r):
                out.append(("code_only_name", L, rec))
            c = canon(slug, rec, it.get("template", ""))
            if c is None:
                out.append(("off_vocab", L, rec))
            elif slug in ("boundaries", "form_structure_and_sense", "transitions", "cross_text_connections"):
                b = rule_check(slug, it, L, rec)
                if b:
                    out.append(("rule_mismatch", L, f"{b} [{rec} | {opts[L4.index(L)]}]"))
        if why:
            own = opts[L4.index(L)]
            # leak: the key quoted (a short key only inside quotation marks), unless the key is part of
            # the option's own text or the passage
            kq = norm(opts[k]).strip(" ,.;:")
            nown, npass = norm(own), norm(passage)
            qs = quoted(why)
            short = len(kq.split()) <= 3
            hit = word = False
            if kq and kq not in nown and kq not in npass:
                if short:
                    hit = any(q == kq or (len(kq) >= 4 and q.startswith(kq + " ")) for q in qs)
                    # a connective or a word the student must find, named outright in the reason
                    word = not hit and slug in ("transitions", "words_in_context") and kq not in PLAIN_WORDS and \
                        re.search(r"\b" + re.escape(kq) + r"\b", norm(why)) is not None
                else:
                    hit = kq in norm(why)
            if hit:
                out.append(("leak_key_quote", L, f"key {opts[k]!r} in: {why[:160]}"))
            if word:
                out.append(("leak_key_word", L, f"key {opts[k]!r} in: {why[:160]}"))
            if slug in GRAMMAR and PRESCRIBE.search(why):
                out.append(("hint_prescribes", L, why[:160]))
            if re.search(r"\b(choice|option|answer) " + key + r"\b|\(" + key + r"\)|\b(the|a) (correct|right|best) (answer|choice|option)\b", why, re.I):
                out.append(("leak_key_letter", L, why[:160]))
            if not hit and len(toks(opts[k])) >= 6:
                shared = {g for g in (grams(why, 6) & kg) - pg - grams(own, 6) if not any(t.isdigit() for t in g)}
                if shared:
                    out.append(("leak_key_echo", L, " ".join(sorted(shared)[0])))
            # whose words does it quote? only where every option has its own words (not Boundaries,
            # whose options share a word and differ in marks)
            stripped = [norm(o).strip(" ,.;:") for o in opts]
            shared_first = {(toks(o) or [""])[0] for o in opts}
            if all(len(o.split()) <= 4 for o in opts) and len(set(stripped)) == 4:
                hits = {i for i, o in enumerate(stripped) if o in qs and not (len(shared_first) == 1 and o in shared_first)}
                ownq = L4.index(L) in hits or any(q and q in nown for q in qs)
                others = hits - {L4.index(L), k}
                if others and not ownq:
                    out.append(("why_other_option", L, f"quotes {', '.join(L4[i] for i in sorted(others))}: {why[:140]}"))
    vals = list(names.values())
    if len(vals) != len(set(v.lower() for v in vals)):
        dup = [v for v, n in Counter(v.lower() for v in vals).items() if n > 1]
        out.append(("dup_name", "", "; ".join(dup)))
    cs = [canon(slug, v) for v in vals]
    if len(cs) == 3 and None not in cs and len(set(cs)) == 1:
        out.append(("dup_archetype3", "", cs[0]))
    whys = [norm((ds.get(L) or {}).get("why_wrong") or "") for L in wrong if ds.get(L)]
    if len([w for w in whys if w]) != len({w for w in whys if w}):
        out.append(("dup_why", "", ""))
    no = [re.sub(r"\s+", " ", o).strip().lower() for o in opts]
    if len(set(no)) < 4:
        out.append(("dup_option", "", " | ".join(opts)))
    sh = shape(opts, k)
    if slug in READING_SK:
        for f, cls in (("only key has hedge", "key_only_hedge"), ("only key has negation", "key_only_negation"),
                       ("key alone breaks the shared first word", "key_breaks_first_word")):
            if f in sh["odd"]:
                out.append((cls, "", opts[k][:120]))
    if sh["far_longer"]:
        out.append(("far_longer", "", f"key {len(opts[k])} vs traps {[len(o) for i, o in enumerate(opts) if i != k]}"))
    if sh["far_shorter"]:
        out.append(("far_shorter", "", f"key {len(opts[k])} vs traps {[len(o) for i, o in enumerate(opts) if i != k]}"))
    return out


# ---------------------------------------------------------------------------------------------- report
def pct(a: int, b: int) -> str:
    return f"{100 * a / b:5.1f}%" if b else "    -"


def shape_stats(items: list[dict]) -> dict:
    n = len(items)
    s = [shape(i["options"], L4.index(i["answer_letter"])) for i in items]
    odd = Counter(f for x in s for f in x["odd"])
    return {"n": n, "longest": sum(x["longest"] for x in s), "strict_longest": sum(x["strict_longest"] for x in s),
            "shortest": sum(x["shortest"] for x in s), "far_longer": sum(x["far_longer"] for x in s),
            "far_shorter": sum(x["far_shorter"] for x in s), "any_odd": sum(bool(x["odd"]) for x in s), "odd": odd,
            "letters": Counter(i["answer_letter"] for i in items)}


def chi2(c: Counter) -> float:
    n = sum(c.values())
    return sum((c.get(L, 0) - n / 4) ** 2 / (n / 4) for L in L4) if n else 0.0


def main(argv: list[str]) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--skill")
    ap.add_argument("--list", metavar="CLASS", help="print every hit of one class")
    ap.add_argument("--unmapped", action="store_true", help="recipe names outside the vocabulary, by count")
    ap.add_argument("--json", metavar="PATH", help="write every hit as JSON")
    ap.add_argument("--examples", type=int, default=3, help="examples per class in the summary")
    ap.add_argument("--sample", type=int, metavar="N", help="print the judgement sample: N items per skill")
    ap.add_argument("--seed", type=int, default=SEED)
    a = ap.parse_args(argv)

    rows = load(a.skill)
    if a.sample:
        by = defaultdict(list)
        for slug, f, it in rows:
            by[slug].append((f, it))
        rng = random.Random(a.seed)
        for slug in sorted(by):
            pool = sorted(by[slug], key=lambda x: x[1]["id"])
            # stratified by tier: a third from each tier, as far as the tier allows
            tiers = {t: [x for x in pool if x[1]["tier"] == t] for t in ("easy", "medium", "hard")}
            per = [a.sample // 3 + (1 if j < a.sample % 3 else 0) for j in range(3)]
            pick = []
            for (t, xs), m in zip(tiers.items(), per):
                pick += rng.sample(xs, min(m, len(xs)))
            for f, it in pick:
                print(f"{slug}\t{f}\t{it['id']}")
        return 0

    hits = []
    for slug, f, it in rows:
        for cls, L, detail in audit_item(slug, it):
            hits.append({"skill": slug, "file": f, "id": it["id"], "class": cls, "letter": L, "detail": detail})
    if a.json:
        json.dump(hits, open(a.json, "w"), indent=1, ensure_ascii=False)

    if a.unmapped:
        c = defaultdict(Counter)
        for h in hits:
            if h["class"] == "off_vocab":
                c[h["skill"]][h["detail"].lower()] += 1
        for slug in sorted(c):
            print(f"\n{slug}: {sum(c[slug].values())} names outside the vocabulary, {len(c[slug])} distinct")
            for r, n in c[slug].most_common(40):
                print(f"  {n:5}  {r}")
        return 0

    if a.list:
        for h in hits:
            if h["class"] == a.list:
                print(f"{h['id']}\t{h['file']}\t{h['letter']}\t{h['detail']}")
        return 0

    items_by = Counter(slug for slug, _, _ in rows)
    traps_by = {s: 3 * n for s, n in items_by.items()}
    per = defaultdict(Counter)            # skill -> class -> traps (or items for item-level classes)
    items_hit = defaultdict(lambda: defaultdict(set))
    for h in hits:
        per[h["skill"]][h["class"]] += 1
        items_hit[h["skill"]][h["class"]].add(h["id"])
    skills = sorted(items_by)
    total_items = sum(items_by.values())
    print(f"R&W trap audit: {total_items} live items, {3 * total_items} traps, {len(skills)} skills "
          f"(satbank/rw/*.json, as satbank/topics/rw.py serves them)\n")

    # 1. classes by skill (items hit)
    short = {"missing_entry": "miss", "empty_recipe": "e.rec", "empty_why": "e.why", "key_entry": "keyent",
             "generic_name": "gener", "code_only_name": "code", "dup_name": "dupnm", "dup_archetype3": "3same",
             "off_vocab": "offvoc", "dup_why": "dupwhy", "leak_key_quote": "lkquot", "leak_key_letter": "lklet",
             "leak_key_word": "lkword", "leak_key_echo": "lkecho", "why_other_option": "swap?", "hint_prescribes": "prescr", "key_only_hedge": "hedge", "key_only_negation": "neg", "key_breaks_first_word": "1stwd", "dup_option": "dupopt", "far_longer": "farlng",
             "far_shorter": "farsht", "rule_mismatch": "rule"}
    print("Items with at least one hit, by skill and class (column key: CLASSES in this file; --examples shows each):")
    print(f"{'skill':28}{'items':>6} " + " ".join(f"{short[c]:>7}" for c in CLASSES))
    for s in skills:
        print(f"{s:28}{items_by[s]:>6} " + " ".join(f"{len(items_hit[s][c]):>7}" for c in CLASSES))
    tot = {c: sum(len(items_hit[s][c]) for s in skills) for c in CLASSES}
    print(f"{'all':28}{total_items:>6} " + " ".join(f"{tot[c]:>7}" for c in CLASSES))
    print(f"{'rate (items)':28}{'':>6} " + " ".join(f"{100 * tot[c] / total_items:>6.1f}%" for c in CLASSES))
    any_item = defaultdict(set)
    serious = {"missing_entry", "empty_recipe", "empty_why", "key_entry", "dup_why", "leak_key_quote", "leak_key_letter",
               "why_other_option", "dup_option", "rule_mismatch", "generic_name"}
    for h in hits:
        if h["class"] in serious:
            any_item[h["skill"]].add(h["id"])
    print("\nItems with a serious hit (structure, generic name, duplicate reason, key leak, swap, duplicate option, rule):")
    for s in skills:
        print(f"  {s:28} {len(any_item[s]):5} / {items_by[s]:5} {pct(len(any_item[s]), items_by[s])}")
    n_any = sum(len(v) for v in any_item.values())
    print(f"  {'all':28} {n_any:5} / {total_items:5} {pct(n_any, total_items)}")

    # per-trap classes as trap rates
    print("\nPer-trap rates (traps hit / traps):")
    for c in ("off_vocab", "code_only_name", "rule_mismatch", "leak_key_quote", "leak_key_letter", "why_other_option"):
        line = "  ".join(f"{s.split('_')[0][:6]} {per[s][c]}" for s in skills if per[s][c])
        print(f"  {c:18} {sum(per[s][c] for s in skills):5} / {3 * total_items} {pct(sum(per[s][c] for s in skills), 3 * total_items)}   {line}")

    print("\nRule checks (label against the option itself), traps with a mechanically checkable label:")
    for s_ in ("boundaries", "form_structure_and_sense", "transitions", "cross_text_connections"):
        if s_ in items_by:
            print(f"  {s_:28} {RULE_CHECKED[s_]:5} of {traps_by[s_]} traps checked, {per[s_]['rule_mismatch']} mismatches")

    # 2. names: vocabulary use
    print("\nTrap names: distinct strings, share that maps to the skill's vocabulary, share that is a vocabulary name word for"
          " word (codes aside), archetype mix:")
    mix = defaultdict(Counter)
    distinct = defaultdict(set)
    exact = Counter()
    for slug, f, it in rows:
        for L, d in (it.get("distractors") or {}).items():
            if L == it.get("answer_letter"):
                continue
            r = (d.get("recipe") or "").strip()
            distinct[slug].add(r.lower())
            mix[slug][canon(slug, r, it.get("template", "")) or "(outside)"] += 1
            exact[slug] += exact_name(slug, r)
    for s in skills:
        n = sum(mix[s].values())
        top = ", ".join(f"{k} {100 * v / n:.0f}%" for k, v in mix[s].most_common(5))
        print(f"  {s:28} {len(distinct[s]):5} distinct, {pct(n - mix[s]['(outside)'], n)} mapped, {pct(exact[s], n)} word for word   {top}")

    # 3. shape and letters against CB
    cb = load_cb(a.skill)
    print("\nOption shape against the official items (ours / CB): key longest (ties count, as check_rw), key strictly"
          " longest, key shortest, key far longer, key far shorter, key the odd one out on a feature")
    for s in skills:
        o = shape_stats([it for sl, _, it in rows if sl == s])
        c = shape_stats(cb.get(s, [])) if cb.get(s) else None
        def two(k):
            return f"{pct(o[k], o['n'])}/{pct(c[k], c['n']) if c else '   -'}"
        print(f"  {s:28} long {two('longest')}  strict {two('strict_longest')}  short {two('shortest')}  "
              f"farL {two('far_longer')}  farS {two('far_shorter')}  odd {two('any_odd')}")
        if c:
            worse = []
            for feat, v in o["odd"].items():
                ro, rc = v / o["n"], c["odd"].get(feat, 0) / c["n"]
                if ro - rc >= 0.05 and v >= 20:
                    worse.append(f"{feat} {100 * ro:.0f}% (CB {100 * rc:.0f}%)")
            if worse:
                print(f"  {'':28}   odd features above CB: " + "; ".join(worse))
    print("\nKey letters (A B C D, chi-square vs even; 7.8 is p = 0.05 with 3 df):")
    for s in skills:
        o = Counter(it["answer_letter"] for sl, _, it in rows if sl == s)
        c = Counter(i["answer_letter"] for i in cb.get(s, []))
        n, m = sum(o.values()), sum(c.values())
        print(f"  {s:28} ours " + " ".join(f"{100 * o[L] / n:4.1f}" for L in L4) + f"  chi2 {chi2(o):6.1f}   CB "
              + (" ".join(f"{100 * c[L] / m:4.1f}" for L in L4) + f"  chi2 {chi2(c):5.1f}" if m else "-"))

    # 4. examples
    if a.examples:
        print("\nExamples per class:")
        for c, (grp, what, fix) in CLASSES.items():
            hs = [h for h in hits if h["class"] == c]
            if not hs:
                continue
            print(f"\n  {c} ({grp}): {what}. {len(hs)} hits. Fix: {fix}.")
            rng = random.Random(a.seed)
            for h in rng.sample(hs, min(a.examples, len(hs))):
                print(f"    {h['id']} [{h['file']}] {h['letter']}: {h['detail'][:200]}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
