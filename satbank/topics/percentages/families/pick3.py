"""Which three named wrong answers print (meeting 2026-12-07, task 5).

The original templates hand `assemble` their named pool in a fixed order and it
prints the first three. In several of them every one of those three sits on the
same side of the key, so the key is the smallest, or the third, option on
nearly every draw, and a student who has seen the template twice knows the
letter before reading the numbers. In others the first three include a percent
of a whole above 100, which nobody who knows what a percent is would pick.

The corrected siblings keep a wider named pool, drop the values a student could
rule out without the mathematics, and let this module choose three of what is
left:

  * the key's place among the four (how many wrong answers sit below it) is
    drawn at random, among the places some fair trio of named mistakes can put
    it, and then one such trio; a template's `weights` tilt that draw where
    its pool makes one place rarer, so each letter is the key 15% to 35% of
    the time;
  * a trio is refused when it lets the key be found by elimination: the key is
    the midpoint of two options (or half one and double the other), two
    options are the key with its decimal point moved, the four are evenly spaced, the key is the hub
    the others are x2, /2, x10 or /10 of, the key sits far from the other three,
    or the key is the only whole number (or the only decimal) on the page.

`sentences` does the same for options that are sentences: no trio in which the
key is the only hedged, absolute or negated statement, or the longest by far.

Nothing here invents a value. Every option it returns is one the template named.
"""

from __future__ import annotations

import itertools
import random
import re
from fractions import Fraction as Q

__all__ = ["three", "sentences", "gives_away", "coin"]

_TENS = (Q(10), Q(100), Q(1, 10), Q(1, 100))
_SIMPLE = (Q(2), Q(3), Q(4), Q(10), Q(100), Q(1, 2), Q(1, 3), Q(1, 4), Q(1, 10), Q(1, 100))


def _related(a: Q, b: Q) -> bool:
    """One is a simple transform of the other: x2, x3, x4, x10, x100, a square or
    a reciprocal (the moves a guesser looks for between options)."""
    if a == 0 or b == 0:
        return False
    return b / a in _SIMPLE or a * b == 1 or b == a * a or a == b * b


def gives_away(key: Q, wrongs) -> bool:
    """Does this set of four let the key be found without the mathematics?"""
    vals = [key] + list(wrongs)
    # the key is the hub: it relates to more of the others than any other option does
    edges = [sum(_related(vals[i], vals[j]) for j in range(4) if j != i) for i in range(4)]
    top = max(edges)
    if top >= 2 and edges[0] == top and edges.count(top) == 1:
        return True
    # four evenly spaced values put the key in the middle half the time
    s = sorted(vals)
    gaps = [s[i + 1] - s[i] for i in range(3)]
    if gaps[0] > 0 and gaps[0] == gaps[1] == gaps[2]:
        return True
    # two options are the key with its decimal point moved (0.4%, 4% and 40%):
    # the key is the centre or the end of a place-value chain
    if sum(w / key in _TENS for w in wrongs) >= 2:
        return True
    # the key is the midpoint of two options, or their geometric middle (half one
    # and double the other: 1%, 2%, 4%)
    for a, b in itertools.combinations(wrongs, 2):
        if a + b == 2 * key or a * b == key * key:
            return True
    # the key sits three spreads or more from the other three
    spread = max(wrongs) - min(wrongs)
    gap = min(abs(key - w) for w in wrongs)
    if spread > 0 and gap >= 3 * spread:
        return True
    # the key is the only whole number, or the only one that is not
    whole = key.denominator == 1
    if all((w.denominator == 1) != whole for w in wrongs):
        return True
    return False


def _snap(v: Q, step: Q) -> Q:
    k = v / step
    n = k.numerator // k.denominator
    if 2 * (k - n) >= 1:
        n += 1
    return n * step


def three(rng: random.Random, key, pool, *, step=Q(1, 100), keep=None, weights=None,
          lone=0.0):
    """Three (why, value) pairs from `pool`, chosen as the module docstring says.

    `pool` is a list of (why, value) or a {name: (why, value)} dict; a value of
    None is a mistake this draw does not admit. Values are snapped to `step`,
    the precision the options print at, before anything is compared, so two
    mistakes that print alike count once and the checks see what the page shows.
    `keep(value)` drops a value a student would rule out on sight. `weights`
    (four numbers) tilts the draw of the key's place where a pool is lopsided,
    and `lone` is the share of draws thrown back when only one place is fair
    (a large percent has no named mistake above it that is still a percent of
    a whole, so without this the key would be D on too many draws).
    Raises ValueError when no trio is fair; the template turns that into an
    ItemError and the registry draws again.
    """
    key = Q(key)
    items = pool.values() if isinstance(pool, dict) else pool
    seen, cands = {key}, []
    for why, value in items:
        if value is None:
            continue
        v = _snap(Q(value), Q(step))
        if v <= 0 or v in seen or (keep is not None and not keep(v)):
            continue
        seen.add(v)
        cands.append((why, v))
    by_place: dict[int, list] = {}
    for trio in itertools.combinations(cands, 3):
        vals = [v for _, v in trio]
        if gives_away(key, vals):
            continue
        by_place.setdefault(sum(v < key for v in vals), []).append(trio)
    if not by_place:
        raise ValueError("no three named mistakes make a fair set of options")
    places = sorted(by_place)
    if len(places) == 1 and rng.random() < lone:
        # every fair trio puts the key in one place: on a draw like this the
        # place gives the letter away, so some of them are drawn again
        raise ValueError("every fair set of options puts the key in one place")
    w = weights or (1, 1, 1, 1)
    place = rng.choices(places, weights=[w[p] for p in places])[0]
    return list(rng.choice(by_place[place]))


# ------------------------------------------------------------------ sentences

_HEDGE = re.compile(r"\b(may|might|could|some|likely|possibl|suggest|probably|appears?)\b", re.I)
_ABSOLUTE = re.compile(r"\b(all|always|every|must|proves?|definitely|certainly|none|never|"
                       r"cannot|caused?|entire|any)\b", re.I)
_NEGATION = re.compile(r"\b(not|no|never|cannot|neither|nor)\b|n't", re.I)


def _features(text: str) -> set:
    f = set()
    if _HEDGE.search(text):
        f.add("hedge")
    if _ABSOLUTE.search(text):
        f.add("absolute")
    if _NEGATION.search(text):
        f.add("negation")
    if re.search(r"\d", text):
        f.add("number")
    return f


def _sentence_giveaway(key: str, wrongs) -> bool:
    texts = [key] + list(wrongs)
    feats = [_features(t) for t in texts]
    for feat in set().union(*feats):
        has = [feat in f for f in feats]
        if has[0] and sum(has) == 1:
            return True                    # the key alone has it
        if not has[0] and sum(has) == 3:
            return True                    # the key alone lacks it
    lens = sorted(((len(t), i) for i, t in enumerate(texts)), reverse=True)
    return lens[0][1] == 0 and lens[0][0] >= 1.15 * lens[1][0]


def sentences(rng: random.Random, key: str, pool):
    """Three (why, sentence) pairs from `pool` that do not single the key out by
    its look: not the only hedged, absolute, negated or numbered sentence, not
    the only one without, and not the longest by 15% or more."""
    items = list(pool.values() if isinstance(pool, dict) else pool)
    fair = [trio for trio in itertools.combinations(items, 3)
            if not _sentence_giveaway(key, [t for _, t in trio])]
    if not fair:
        raise ValueError("no three wrong conclusions leave the key unmarked")
    return list(rng.choice(fair))


def coin(name: str, seed: int) -> float:
    """The draw that decides grid-in or multiple choice, fixed by the seed alone.

    A sibling throws back more multiple-choice draws than its parent (no fair
    trio, or every fair trio puts the key in one place). If the format came
    from the same stream, every throw-back would be another chance at a
    grid-in, and the sibling would serve more grid-ins than its parent. Drawn
    from its own stream, the format of a seed is settled before any draw is
    thrown back, so the parent's share of each format is kept.
    """
    return random.Random(f"{name}#{seed}").random()
