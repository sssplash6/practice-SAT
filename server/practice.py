"""Building a mixed practice set that does not feel repetitive.

The bank can make thousands of distinct items per template, so never repeating
a question is the easy half. The hard half is that sixty questions drawn from
one subtopic can all be distinct and still feel like the same question sixty
times, because they share a shape: the same template with new numbers, the same
opening sentence, the same skill, the same answer form, four multiple choice in
a row, three hard in a row.

So this does not sample. It schedules. Every slot in the set is filled by
scoring a handful of candidates against what the student has just seen and
taking the least similar one. Sameness is counted on seven features at once --
template, skill, opening words, format, difficulty, whether there is a figure,
and the shape of the answer -- each weighted by how much it actually shows, and
faded by how far back it was. A template used earlier in the same set is also
penalised on its own, so the set spreads across every template a topic has
rather than leaning on whichever one happened to come up first.

The student's own history is the outer loop: seeds are walked from a per-learner
offset and never reissued, so a second sitting is not the first one again.
"""

from __future__ import annotations

import functools
import hashlib
import json
import logging
import re
import zlib
from dataclasses import dataclass, field

from satbank import serving
from satbank.item import ItemError
from satbank.scenarios import situation as situations
from satbank.registry import generate, templates, topic_of
from satbank.topic import load_topics

from .scoring import answer_fits_box

log = logging.getLogger("satf.practice")

# How much each kind of sameness stings. These are not equal: two questions
# from the same template read as the same question, while two that happen to
# both be medium barely register.
WEIGHT = {
    "template": 100,
    "opening": 62,      # the same first words means the same story
    "skill": 38,
    "answer": 9,
    "difficulty": 8,
    "fmt": 6,
    "figure": 5,
}
WINDOW = 8              # how far back sameness is still felt
SPREAD = 46             # penalty per earlier use of the template in this set
CANDIDATES = 7          # templates tried per slot before picking
SEED_TRIES = 60         # how far to walk the seed space for an unused one
FILLER = "near-miss arithmetic slip"   # satbank's unnamed near value (progress.FILLER)

# Serving siblings (satbank/serving.py). A sibling is left out of the pools and drawn in place of its parent by
# Builder.draw: a REPLACED sibling always (task 5, a corrected template), a VARIANTS sibling with its share p
# (task 3, a scenario-driven template). VARIANTS_ON = False turns the variants back into ordinary pool members
# (no swap); REPLACED always applies. The parent still generates by (template, seed) for saved questions.
VARIANTS_ON = True

# Situation-aware serving (meeting 2026-12-07 task 3). A math word problem's situation is its actor as
# satbank/scenarios/situation.py reads it (farm, gym, bakery ...), the labeller tools/scenario_measure.py counts by.
#   SITUATION       cost per earlier card of this set or module with the same situation (penalty; blueprint.fill
#                   adds module 1's for a module 2). Soft: the least bad candidate still fills the slot.
#   SITUATION_MET   cost of a card whose (family, situation) the learner met before (blueprint.fill), so another
#                   template is preferred when the walk below found no new story.
#   SITUATION_SEEDS extra seeds Builder._make walks past a card whose (family, situation) the learner has met or
#                   whose situation the module being built already shows (Builder.busy); then the first is served.
# SITUATIONS_ON = False turns all three off (R&W never has a situation).
SITUATIONS_ON = True
SITUATION = 300
SITUATION_MET = 120
SITUATION_SEEDS = 6
SITUATION_WINDOW = 22   # cards back that a repeated situation still costs: one module


def parent_of(template: str) -> str | None:
    """The parent a serving sibling stands in for (satbank/serving.py), else None."""
    return serving.sibling_of().get(template)


def replaced(template: str) -> str:
    """meeting 2026-12-08: REPLACED. The template a NEW question of `template` comes from when it is not drawn
    through Builder.draw: a task-5 REPLACED parent is retired, so its corrected sibling, followed to the end of a
    chain (as daily.served does); else the template itself. Scenario VARIANTS never apply here (a fixed form is
    the same for everyone). The parent still regenerates by (template, seed) for saved questions."""
    seen = set()
    while template in serving.REPLACED and template not in seen:
        seen.add(template)
        template = serving.REPLACED[template]
    return template


def _out_of_pools() -> set[str]:
    return set(serving.REPLACED.values()) | ({v for vs in serving.VARIANTS.values() for v, _ in vs}
                                             if VARIANTS_ON else set())

_CACHE: dict = {}


def catalogue() -> dict:
    """Template names by topic, plus each topic's domain. Warmed once."""
    if not _CACHE:
        names = templates()                      # also warms the lazy globals
        topics = load_topics()
        by_topic: dict[str, list[str]] = {}
        hidden = _out_of_pools()             # served only in place of their parent (Builder.draw)
        for n in names:
            if n not in hidden:
                by_topic.setdefault(topic_of(n), []).append(n)
        _CACHE["by_topic"] = {k: sorted(v) for k, v in by_topic.items()}
        _CACHE["topics"] = topics
    return _CACHE


# ------------------------------------------------------------------ features

_NUM = re.compile(r"[\d,.]+")
_WORD = re.compile(r"[a-z]+")


def opening(stem: str) -> str:
    """The first few words with numbers flattened, which is the story's face.

    "A photograph in the shape of a square has a side length of 76 units" and
    the same sentence with 91 units are the same question to read, so the
    digits are taken out before comparing.
    """
    flat = _NUM.sub("#", stem.lower())
    return " ".join(_WORD.findall(flat)[:6])


_TOKEN = re.compile(r"[A-Za-z][A-Za-z\u2019'\-]*|\d[\d,.]*\d|\d|[^\sA-Za-z\d]")
_FUNCTION = frozenset("""a an the this that these those it its they their he she his her we our one of in on at by for
to from with into over under about after before during since as and but or so yet if when while because although
though which who whose what where how is are was were has have had""".split())


def passage_opening(text: str) -> str:
    """An R&W passage's first three tokens as a frame: a name is N, another content word w, a number #,
    function words and marks kept. "Senegalese novelist Mohamed ..." and "Ghanaian artist Ibrahim ..." are
    both "N w N", the profile opener a student notices when it comes twice (meeting 2026-12-07, task 4)."""
    out = []
    for t in _TOKEN.findall(text or "")[:3]:
        low = t.lower()
        out.append(low if low in _FUNCTION or not t[0].isalnum() else "#" if t[0].isdigit()
                   else "N" if t[0].isupper() else "w")
    return " ".join(out)


def rw_rule(source_id: str | None) -> str | None:
    """An R&W item's rule family: its id's template code up to the first underscore
    (boundaries.S1_period.hard.w5b1_01 -> boundaries:S1, form_structure_and_sense.R4_present... -> ...:R4)."""
    parts = (source_id or "").split(".")
    return f"{parts[0]}:{parts[1].split('_')[0]}" if len(parts) > 1 else None


@functools.lru_cache(maxsize=1024)
def rw_rule_of(template: str) -> str | None:
    """The rule family of an R&W template (every item of a template shares its code)."""
    try:
        return rw_rule(generate(template, 0).source_id)
    except Exception:
        return None


def answer_shape(item) -> str:
    """What the answer looks like, not what it is."""
    sample = item.choices[0] if item.choices else str(item.answer)
    s = sample.replace("−", "-").strip()
    if "√" in s or "sqrt" in s:
        return "radical"
    if "π" in s:
        return "pi"
    if "(" in s and "," in s:
        return "point"
    if "/" in s:
        return "fraction"
    if re.fullmatch(r"-?[\d,]+\.\d+", s):
        return "decimal"
    if re.fullmatch(r"-?[\d,]+", s):
        return "integer"
    return "expression"


@dataclass
class Card:
    """One generated item plus the features the scheduler compares on."""
    key: str
    seed: int
    item: object
    topic: str
    feats: dict = field(default_factory=dict)

    @classmethod
    def of(cls, key: str, seed: int, item, topic: str) -> "Card":
        # an R&W item's stem is one sentence shared by its whole skill and its skill line is its own passage's
        # subtype, so neither tells two items apart: its passage's opener and its rule family do (task 4)
        rw = topic.startswith("rw_") and getattr(item, "text", None)
        return cls(key, seed, item, topic, {
            "template": key,
            "opening": passage_opening(item.text) if rw else opening(item.stem),
            "skill": (rw_rule(getattr(item, "source_id", None)) or item.skill) if rw else item.skill,
            "answer": answer_shape(item),
            "difficulty": item.difficulty,
            "fmt": item.fmt,
            "figure": bool(item.figure),
            # meeting 2026-12-07 task 3: the word problem's situation (None for R&W and bare mathematics)
            "situation": None if rw or topic.startswith("rw_") else situations.of_item(item),
        })


def stem_hash(stem: str) -> str:
    return hashlib.sha1(stem.encode("utf-8")).hexdigest()[:16]


def question_hash(item) -> str:
    """Identity of the whole rendered question, including a figure's numbers."""
    data = (item.stem, list(item.choices), item.figure, item.table) + ((item.text,) if item.text else ())
    return hashlib.sha1(json.dumps(data, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:16]


# ------------------------------------------------------------------ ordering

def interleave(basket: dict[str, int]) -> list[str]:
    """Spread the topics out, so a set of three topics is not three blocks.

    Always take from whichever topic has most left, unless that is the one just
    taken and something else remains -- which is the standard way to lay out a
    multiset with no two neighbours alike, and it succeeds whenever no single
    topic holds more than half the slots.
    """
    left = {k: v for k, v in basket.items() if v > 0}
    order: list[str] = []
    prev = None
    while left:
        ranked = sorted(left, key=lambda k: (-left[k], k))
        pick = next((k for k in ranked if k != prev), ranked[0])
        order.append(pick)
        prev = pick
        left[pick] -= 1
        if not left[pick]:
            del left[pick]
    return order


# ------------------------------------------------------------------ scoring

def penalty(card: Card, recent: list[Card], used: dict[str, int]) -> float:
    """How much this card repeats what just went by. Lower is fresher."""
    score = SPREAD * used.get(card.key, 0)
    for back, earlier in enumerate(reversed(recent[-WINDOW:]), start=1):
        fade = (WINDOW - back + 1) / WINDOW
        for feature, w in WEIGHT.items():
            if card.feats[feature] == earlier.feats[feature]:
                score += w * fade
    # the situation cost looks back one module's length (meeting 2026-12-07 task 3): over a whole 60-item
    # one-topic set it piled up past the template and opening weights and put one template twice in a row
    return score + situation_cost(card, recent[-SITUATION_WINDOW:])


def situation_cost(card: Card, earlier) -> float:
    """meeting 2026-12-07 task 3: SITUATION per earlier card (or situation label) telling the same story. `earlier`
    holds cards (anything with feats) or situation strings (a module 1's, from blueprint.Avoid)."""
    sit = card.feats.get("situation") if SITUATIONS_ON else None
    if not sit:
        return 0
    return SITUATION * sum(1 for e in earlier
                           if (e if isinstance(e, str) else (getattr(e, "feats", None) or {}).get("situation")) == sit)


# ------------------------------------------------------------------ building

class Builder:
    """Holds the walk through the seed space for one learner."""

    def __init__(self, learner: str, seen: set[tuple[str, int]], seen_stems: set[str],
                 dedupe: str = "stem"):
        self.learner = learner
        self.seen = set(seen)
        self.seen_stems = set(seen_stems)
        if dedupe not in ("stem", "question"):
            raise ValueError("dedupe is stem or question")
        self.dedupe = dedupe
        self.cursor: dict[str, int] = {}
        # Seven templates are offered per slot and one is taken, so six items
        # were generated to be thrown away. Held here instead, they are the
        # candidates for the next slot, and each template generates about once
        # per pass over the pool rather than once per slot. On the topic where
        # fresh stems are hardest to find this took a set from 8.6s to 0.4s.
        self.stash: dict[str, Card] = {}
        # A template whose seeds all lead back to stems already used is spent
        # for this set. Without remembering that, it is retried at every later
        # slot and walks the whole seed budget again each time -- which was
        # three templates turning a sixty-question set into 18,000 generations.
        self.spent: set[str] = set()
        # parent template -> the sibling whose card is in the stash for it (serving.VARIANTS / REPLACED), and
        # how many times each parent has been drawn (the variant choice is per learner and per draw)
        self.via: dict[str, str] = {}
        self.turns: dict[str, int] = {}
        # meeting 2026-12-07: templates a set asked for by name (a 'like' drill, a chosen type) serve as
        # themselves or their corrected REPLACED sibling, never a scenario variant
        self.pinned: set[str] = set()
        self.variants = True             # False: no scenario variant at all (contests, meeting 2026-12-07)
        # meeting 2026-12-07 task 3: the (family, situation) pairs this learner has met, so a template's walk
        # prefers a seed whose story is new to them in that family. Cards kept here add to it; the learner's
        # history (`seen`) is read per family on first need (one cached regeneration per seen pair,
        # situations.at). `busy`: situations the module being built already shows (blueprint.fill sets it).
        self.met: set[tuple[str, str]] = set()
        self.busy: set[str] = set()
        self._history = tuple(seen)
        self._history_by_family: dict[str, list[tuple[str, int]]] | None = None
        self._read: set[str] = set()

    def _start(self, key: str) -> int:
        """Where this learner begins in this template's seed space."""
        return zlib.crc32(f"{self.learner}:{key}".encode()) % 100_000

    def draw(self, key: str, topic: str) -> Card | None:
        """Next item from this template the learner has not had. None if spent.

        A parent in satbank/serving.py serves its sibling instead (always for REPLACED, with share p for
        VARIANTS); the card carries the sibling's name, and is stashed under it, with `via` pointing the
        parent at it so the next draw of the parent returns the same held card."""
        held = self.stash.get(self.via.get(key, key)) or self.stash.get(key)
        if held is not None:
            return held
        if key in self.spent:
            return None
        use = self._serve_as(key)
        card = self._make(use, topic) if use not in self.spent else None
        if card is None and use != key:
            self.spent.add(use)
            # a variant with nothing left: what the parent serves without it (its REPLACED sibling, else itself)
            rest = serving.REPLACED.get(key, key)
            if rest != use and rest not in self.spent:
                card = self._make(rest, topic)
        if card is None:
            self.spent.add(key)
            return None
        self.stash[card.key] = card
        if card.key != key:
            self.via[key] = card.key
        else:
            self.via.pop(key, None)
        return card

    def _serve_as(self, key: str) -> str:
        """Which template serves a draw of `key`: one of its VARIANTS by share, else its REPLACED sibling, else
        itself. Variants come first so a scenario variant (task 3) still serves when task 5 replaced the parent;
        the rest of the share goes to the corrected sibling, never to the replaced parent."""
        rest = serving.REPLACED.get(key, key)
        options = serving.VARIANTS.get(key) if VARIANTS_ON and self.variants and key not in self.pinned else None
        if not options:
            return rest
        turn = self.turns[key] = self.turns.get(key, 0) + 1
        roll = (zlib.crc32(f"{self.learner}:{key}:{turn}".encode()) % 10_000) / 10_000
        for variant, share in options:
            if roll < share:
                return variant
            roll -= share
        return rest

    def met_before(self, card: Card) -> bool:
        """meeting 2026-12-07 task 3: has this learner met this card's family in this situation?"""
        sit = card.feats.get("situation") if SITUATIONS_ON else None
        if not sit:
            return False
        fam = situations.family(card.key)
        if fam not in self._read:
            self._read.add(fam)
            if self._history_by_family is None:
                self._history_by_family = {}
                for t, s in self._history:
                    self._history_by_family.setdefault(situations.family(t), []).append((t, s))
            for t, s in self._history_by_family.get(fam, ()):
                was = situations.at(t, s)
                if was:
                    self.met.add((fam, was))
        return (fam, sit) in self.met

    def served(self, card: Card) -> None:
        """meeting 2026-12-07 task 3: the learner is shown this card, so its (family, situation) is met. Not part of
        keep(): a card kept only to move a walk on (a wrong tier) was never shown."""
        if card.feats.get("situation"):
            self.met.add((situations.family(card.key), card.feats["situation"]))

    def _stale(self, card: Card) -> bool:
        """A card whose story this learner has met in its family, or that the module being built shows already."""
        sit = card.feats.get("situation")
        return bool(sit) and (sit in self.busy or self.met_before(card))

    def _make(self, key: str, topic: str) -> Card | None:
        base = self._start(key)
        k = self.cursor.get(key, 0)
        # meeting 2026-12-07 task 3: walk up to SITUATION_SEEDS seeds past stale stories (_stale), then serve the
        # first stale one: other seeds first, never an empty draw
        fresh = SITUATIONS_ON and not topic.startswith("rw_")
        spare, skips = None, 0
        for _ in range(SEED_TRIES):
            seed = base + k
            k += 1
            if (key, seed) in self.seen:
                continue
            try:
                item = generate(key, seed)
            except ItemError:
                continue                      # some seeds have no valid item
            except Exception:
                log.exception("template %s failed at seed %d", key, seed)
                return None
            if self.signature(item) in self.seen_stems:
                continue
            if item.fmt == "spr" and not answer_fits_box(item.answer):
                continue                      # no accepted form of the answer fits the grid-in box
            card = Card.of(key, seed, item, topic)
            if fresh and self._stale(card):
                spare = spare or card
                skips += 1
                if skips <= SITUATION_SEEDS:
                    continue
                card = spare
            self.cursor[key] = k
            return card
        self.cursor[key] = k
        return spare

    def keep(self, card: Card) -> None:
        self.seen.add((card.key, card.seed))
        self.seen_stems.add(self.signature(card.item))
        self.stash.pop(card.key, None)
        for parent in [p for p, kid in self.via.items() if kid == card.key]:
            del self.via[parent]

    def signature(self, item) -> str:
        """R&W stems repeat across passages ("Which choice completes the text ..."), so a
        passage item is always told apart by the whole question, as the drill stores it."""
        return question_hash(item) if self.dedupe == "question" or item.text else stem_hash(item.stem)


def build(basket: dict[str, int], learner: str,
          seen: set[tuple[str, int]] | None = None,
          seen_stems: set[str] | None = None) -> list[Card]:
    """The mixed set: one card per question the student asked for."""
    cat = catalogue()
    order = interleave(basket)
    b = Builder(learner, seen or set(), seen_stems or set())

    chosen: list[Card] = []
    used: dict[str, int] = {}
    last_at: dict[str, int] = {}

    for slot, topic in enumerate(order):
        pool = cat["by_topic"].get(topic, [])
        if not pool:
            log.warning("no templates for topic %s", topic)
            continue

        # try the templates this set has leaned on least, and among equals the
        # ones it has not touched for longest
        live = [t for t in pool if t not in b.spent]
        ranked = sorted(live or pool, key=lambda t: (used.get(t, 0), last_at.get(t, -1), t))

        cards, drawn_from = [], {}
        for key in ranked[:CANDIDATES]:
            card = b.draw(key, topic)
            if card:
                cards.append(card)
                drawn_from[id(card)] = key
        if not cards:                          # this topic is spent for them
            for key in ranked[CANDIDATES:]:
                card = b.draw(key, topic)
                if card:
                    cards.append(card)
                    drawn_from[id(card)] = key
                    break
        if not cards:
            log.warning("topic %s is exhausted for learner %s", topic, learner[:8])
            continue

        # meeting 2026-12-07 task 3: a card served as a sibling carries the sibling's key, so the pool key it
        # was drawn from is counted too (else the ranking keeps offering that parent), and a card that repeats
        # the previous one's template or opening loses to any card that does not, whatever the situation cost
        prev = chosen[-1] if chosen else None

        def back_to_back(c):
            return bool(prev) and (c.key == prev.key or c.feats.get("opening") == prev.feats.get("opening"))

        best = min(cards, key=lambda c: (back_to_back(c), penalty(c, chosen, used)))
        b.keep(best)
        chosen.append(best)
        for k in {best.key, drawn_from[id(best)]}:
            used[k] = used.get(k, 0) + 1
            last_at[k] = slot

    return chosen


# ------------------------------------------------------------------ the wire

@functools.lru_cache(maxsize=4096)
def _skill(key: str, seed: int) -> str:
    return generate(key, seed).skill


def skill_of(q: dict) -> str | None:
    """What a question tests, in the bank's words. The stored diagnostic forms
    and shelf mocks predate the field, so for them it is read off the item."""
    if q.get("skill"):
        return q["skill"]
    return _skill(q["key"], q["seed"]) if "key" in q else None


@functools.lru_cache(maxsize=4096)
def _mc_for_spr(key: str, seed: int):
    try:
        return generate(key, seed, fmt="mcq")
    except Exception:
        return None


def spr_reasons(key: str, seed: int, item) -> list[list[str]]:
    """Named grid-in values, with a same-parameter MC version as a fallback."""
    own = getattr(item, "spr_reasons", None)
    if own:
        return [list(x) for x in own]
    mistakes = getattr(item, "spr_mistakes", None)
    if mistakes:
        return [[m.reason, str(m.value)] for m in mistakes if getattr(m, "reason", None)
                and getattr(m, "value", None) is not None]
    if item.fmt != "spr":
        return []
    mc = _mc_for_spr(key, seed)
    if mc is None or mc.key != item.key or mc.params != item.params:
        return []
    return [[reason, value] for reason, value in zip(mc.reasons, mc.choices) if reason]


def to_question(card: Card, n: int) -> dict:
    """The stored form: everything, key included. Stripped before it is served."""
    topics = catalogue()["topics"]
    it = card.item
    steps = getattr(it, "steps", ()) or ()
    step_of = getattr(it, "step_of", ()) or ()
    return {
        "id": f"p{n:03d}",
        "key": card.key,
        "seed": card.seed,
        "topic": card.topic,
        "topic_name": topics[card.topic].name,
        "domain": topics[card.topic].domain,
        "difficulty": it.difficulty,
        "skill": it.skill,
        "type": it.fmt,
        "stem": it.stem,
        "choices": list(it.choices),
        "latex": list(it.latex_choices),
        "figure": it.figure,
        "table": it.table,
        "answer": it.answer,
        "rationale": it.rationale,
        "reasons": list(it.reasons),
        "spr_reasons": spr_reasons(card.key, card.seed, it),
        # the bank's stand-in for an unnamed near value (progress.FILLER); the
        # key's empty reason is not a filler
        "filler": [reason == FILLER for reason in it.reasons],
        "steps": [getattr(step, "text", str(step)) for step in steps],
        "step_of": [dict(s) if isinstance(s, dict) else
                    ({"at": getattr(s, "at", None), "wrong": getattr(s, "wrong", None)} if s else None)
                    for s in step_of],
        "desmos": getattr(it, "desmos", None),
        "figure_alt": getattr(it, "figure_alt", None),
        "ask": getattr(it, "ask", None),
        "text": getattr(it, "text", None),
        "table_title": getattr(it, "table_title", None),
        "band": getattr(it, "band", None),
    }
