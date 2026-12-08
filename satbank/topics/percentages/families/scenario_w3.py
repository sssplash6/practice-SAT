"""Scenario-driven siblings, task 3 wave 3, group W3d (spec/meeting-2026-12-07/scenarios/WAVE3.md).

Each keeps its parent's mathematics, difficulty labels, formats and named wrong answers, and takes its situation
from the shared scenario library (satbank/scenarios), one case per seed, as le2.coefficient_gridin_alt2 does.

  pct.reverse_alt2      percent   the starting amount from the amount after the case's percent (parent
                                  basic.py reverse, its three frames with their tiers):
                                    is_p_of           (easy)   the amount after is stated as P% of the start,
                                                               P = 100 - p, from a decrease or share-taken case;
                                    increased_to      (medium) the amount after an increase of p%;
                                    removed_remained  (hard)   the amount after a decrease of p% (not a share
                                                               taken away: "60% less than the charge" does not
                                                               read for the part a dental plan leaves).
                                  MCQ and grid-in in every frame. The parent's pools, plus named mistakes on
                                  the other side of the key (its pools sit mostly below the key), chosen three
                                  at a time by `pick3.three` as the task 5 siblings do.
  pct.conclusion_alt3   survey    the parent's vote split by channel (data.py conclusion), as a survey of the
                                  case's people answered two ways: the one supported conclusion is that one
                                  group was more likely to give the answer; the overall share stays under 50%,
                                  so the claims about everyone are unsupported. Medium MCQ. Only cases whose
                                  population is people (who can answer a survey) are read. The parent's named
                                  wrong conclusions, plus the two the task 5 sibling conclusion_alt2 added,
                                  chosen by `pick3.sentences`.

Not written (one line each, for the lead): pct.repeated_rate (no percent case names the part, "the units
returned", and few are a per-period count that repeats); pct.of (its hard frame, the most of an element a
sample may hold by mass at a fraction of a percent, has no case in any structure, and serving needs that shape).

params carry `case` and every number the audit needs; the audit never reads the case.
"""

from __future__ import annotations

import random
import re

from ....item import ItemError
from ....scenarios import draw, pick, units
from ..values import Q, dec, grid, mcq, places_needed, q, spr, text_mcq
from .pick3 import coin, sentences, three

__all__ = ["reverse_alt2", "conclusion_alt3"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


def _cap(s: str) -> str:
    return s[:1].upper() + s[1:]


def _subj(phrase: str) -> str:
    """A quantity as the subject of "is": close an aside it ends on ("the amount paid, including the tip,")."""
    return phrase + "," if phrase.count(",") % 2 == 1 else phrase


def _p(v) -> str:
    return dec(v, places_needed(v))


def _three(rng, key, pool, **kw):
    try:
        return three(rng, key, pool, **kw)
    except ValueError as exc:
        raise ItemError(str(exc)) from None


# ================================================================ pct.reverse_alt2

REV_NAME = "pct.reverse_alt2"
# the key's place (0 to 3 wrong answers below it) per frame, measured over seeds 0 to 999 so each letter is the
# key 15% to 35% of the time over the template
REV_WEIGHTS = {"is_p_of": (1.3, 1, 0.7, 2), "increased_to": (4, 1, 0.7, 1.3),
               "removed_remained": (4, 1, 0.7, 1.3)}
REV_SPR = 0.25          # the parent's share of grid-ins


def _amount_ok(v: Q, unit: str) -> bool:
    """A number this situation can print: a whole count, whole cents, or at most two decimals."""
    if unit == "count":
        return v.denominator == 1
    return (v * 100).denominator == 1


def _ask(case, phrase: str) -> str:
    """The question for the starting amount, with its unit when it has one the phrase does not name."""
    u = case.roles["base"].unit
    if u == "count":
        return f"What is {phrase}?"
    many = units.unit(u).many
    if f"in {many}" in phrase:
        return f"What is {phrase}?"
    return f"What is {_subj(phrase)} in {many}?" if phrase.count(",") % 2 == 1 else \
        f"What is {phrase}, in {many}?"


def _rev_case(frame):
    if frame == "increased_to":
        return lambda c: c.sign == 1
    if frame == "removed_remained":
        return lambda c: c.sign == -1 and c.roles["pct"].kind != "percent.share"
    return lambda c: c.sign == -1


def _align(base_def: str, new_def: str) -> str:
    """The amount after, named the way the start is named, since the template prints no setup sentence:
    "the number of Friday's packages that arrived on time" becomes "the number of packages delivered on Friday
    that arrived on time", and "the number of seeds that do not sprout" beside "the number of pepper seeds planted"
    becomes "the number of pepper seeds that do not sprout"."""
    day = re.fullmatch(r"the number of (\w+)'s (\w+) (that .+)", new_def)
    if day and base_def.startswith(f"the number of {day.group(2)} ") and day.group(1) in base_def:
        return f"{base_def} {day.group(3)}"
    whole, part = re.match(r"the number of (\w+) (\w+)\b", base_def), re.match(r"the number of (\w+) ", new_def)
    if whole and part and whole.group(2) == part.group(1) and whole.group(1) != part.group(1):
        return new_def.replace(f"the number of {part.group(1)}", f"the number of {whole.group(1)} {part.group(1)}", 1)
    return new_def


def reverse_alt2(rng: random.Random, seed: int, *, case_id=None, frame=None, base=None, pct=None,
                 fmt=None):
    """The starting amount, given the amount after the case's percent (pct.reverse in a library situation)."""
    # the frame, like the format, is fixed by the seed alone (the parent's shares), so a thrown-back draw keeps
    # it and the 18 seeds serving surveys make every (tier, format) the parent makes
    frame = frame or random.Random(f"{REV_NAME}#frame1#{seed}").choice(
        ["is_p_of", "is_p_of", "increased_to", "removed_remained"])
    ok = _rev_case(frame)
    case = pick(rng, "percent", upto=WAVE, where=lambda c: ok(c) and (case_id is None or c.id == case_id))
    unit = case.roles["base"].unit
    b = q(base) if base is not None else draw(rng, case, "base")
    p = q(pct) if pct is not None else draw(rng, case, "pct")
    if not 0 < p < 100:
        raise ItemError("the percent must leave something of the start")
    new = b * (100 + case.sign * p) / 100
    lo, hi = case.limits.get("new", (0, 10 ** 12))
    if not Q(str(lo)) <= new <= Q(str(hi)) or not _amount_ok(new, unit):
        raise ItemError("the amount after the change is not one this situation prints")
    key, r = b, new
    shown = units.qty(new, unit)
    base_def, new_def = case.text["base_def"], _align(case.text["base_def"], case.text["new_def"])
    opening = f"{_cap(case.actor)} {case.scene}."
    amount = ("a count" if unit == "count" else "a number of dollars" if unit == "dollar"
              else f"a number of {units.unit(unit).many}")
    near = r <= 1000          # a percent taken from a large amount as a count prints the amount itself
    if frame == "is_p_of":
        P = 100 - p
        stem = (f"{opening} {_cap(_subj(new_def))} is {shown}, which is {_p(P)}% of {base_def}. "
                f"{_ask(case, base_def)}")
        pool = {
            "part_over_percent": ("divided the part by the percent and stopped, leaving the 100 out", r / P),
            "part_less_percent": (f"subtracted the percent from the part as though it were {amount}", r - P if near else None),
            "part_plus_percent": (f"added the percent to the part as though it were {amount}", r + P if near else None),
            "percent_of_part": ("took the percent of the part instead of dividing by it", r * P / 100),
            "halved": ("treated the part as half of the whole", 2 * r if P != 50 else None),
            "rest_as_percent": (f"used {_p(p)}%, the rest of the whole, as the percent the part is",
                                r * 100 / p),
            "rest_added": (f"added {_p(p)}% of the part back on instead of dividing by {_p(P)}%",
                           r * (100 + p) / 100),
            "decimal_slip": (f"wrote {_p(P)}% as {dec(P / 1000, places_needed(P / 1000, 4))} instead of "
                             f"{dec(P / 100, places_needed(P / 100, 4))}", r * 1000 / P),
        }
        tier, used = "easy", P
        rationale = (f"{shown} is {_p(P)}% of the start, so the start is {dec(r, places_needed(r))} ÷ "
                     f"{dec(P / 100, places_needed(P / 100, 4))} = {dec(key, places_needed(key))}.")
    elif frame == "increased_to":
        f = 1 + p / 100
        stem = (f"{opening} {_cap(_subj(new_def))} is {shown}, which is {_p(p)}% more than {base_def}. "
                f"{_ask(case, base_def)}")
        pool = {
            "increase_again": (f"increased by {_p(p)}% again instead of undoing the increase", r * f),
            "decrease_instead": (f"took {_p(p)}% off the result instead of dividing by the increase",
                                 r * (1 - p / 100)),
            "decimal_multiplier": (f"wrote {_p(p)}% as {dec(p / 10, places_needed(p / 10, 3))} instead of "
                                   f"{dec(p / 100, places_needed(p / 100, 3))}, dividing by "
                                   f"{dec(1 + p / 10, places_needed(1 + p / 10, 3))} rather than by "
                                   f"{dec(f, places_needed(f, 4))}", r / (1 + p / 10) if p < 10 else None),
            "result_less_percent": (f"subtracted the percent from the result as though it were {amount}",
                                    r - p if near else None),
            "result_over_percent": ("divided the result by the percent", r / p),
            "result_plus_percent": (f"added the percent to the result as though it were {amount}",
                                    r + p if near else None),
            "as_decrease": (f"divided by {dec(1 - p / 100, places_needed(1 - p / 100, 4))} as though the "
                            f"{_p(p)}% were a decrease", r / (1 - p / 100)),
            "the_increase": (f"gave the amount of the increase, {_p(p)}% of the start, instead of the start",
                             key * p / 100),
        }
        tier, used = "medium", p
        rationale = (f"The amount after is the start times {dec(f, places_needed(f, 4))}, so the start is "
                     f"{dec(r, places_needed(r))} ÷ {dec(f, places_needed(f, 4))} = "
                     f"{dec(key, places_needed(key))}.")
    else:
        f = 1 - p / 100
        stem = (f"{opening} {_cap(_subj(new_def))} is {shown}, which is {_p(p)}% less than {base_def}. "
                f"{_ask(case, base_def)}")
        pool = {
            "divided_by_the_percent": (f"divided by {dec(p / 100, places_needed(p / 100, 4))} instead of by "
                                       f"{dec(f, places_needed(f, 4))}", r * 100 / p),
            "added_the_percent_back": (f"added {_p(p)}% of what remained back on instead of dividing by the "
                                       "percent that was left", r * (1 + p / 100)),
            "the_removed": ("gave the amount of the decrease instead of the amount before it", key - r),
            "percent_as_count": (f"subtracted the percent from what remained as though it were {amount}",
                                 r - p if near else None),
            "percent_of_remainder": (f"took {_p(p)}% of what remained rather than of the start", r * p / 100),
            "decrease_again": (f"took {_p(p)}% off again instead of undoing the decrease", r * f),
            "halved": ("treated what remained as half of the start", 2 * r if p != 50 else None),
            "decimal_slip": (f"wrote {_p(p)}% as {dec(p / 10, places_needed(p / 10, 3))} instead of "
                             f"{dec(p / 100, places_needed(p / 100, 3))}, dividing by "
                             f"{dec(1 - p / 10, places_needed(1 - p / 10, 3))}", r / (1 - p / 10) if p < 10
                             else None),
        }
        tier, used = "hard", p
        rationale = (f"What remained is {dec(100 - p, places_needed(100 - p))}% of the start, so the start is "
                     f"{dec(r, places_needed(r))} ÷ {dec(f, places_needed(f, 4))} = "
                     f"{dec(key, places_needed(key))}.")
    # only values this situation can print exactly: no "2.5 tickets", no fraction of a cent
    pool = {k: (why, v) for k, (why, v) in pool.items()
            if v is not None and v > 0 and v != key and _amount_ok(q(v), unit)}
    P = {"kind": "pct_reverse_alt2", "result": float(r), "p": float(used), "frame": frame, "ask": "original",
         "round_to": None, "case": case.id}
    skill = "the whole from a part"
    fmt = fmt or ("spr" if coin(REV_NAME, seed) < REV_SPR else "mcq")
    if fmt == "spr":
        if len(grid(key).replace("-", "")) > 5:
            raise ItemError("the starting amount does not fit the grid")
        return spr(REV_NAME, skill, tier, seed, stem, key, rationale, mistakes=list(pool.values()), params=P)
    picked = _three(rng, key, pool, weights=REV_WEIGHTS[frame],
                    keep=(lambda v: v.denominator == 1) if unit == "count" else None)
    return mcq(REV_NAME, skill, tier, seed, stem, key, picked, rng, rationale,
               style="money" if unit == "dollar" else "plain", params=P)


# ============================================================= pct.conclusion_alt3

CON_NAME = "pct.conclusion_alt3"
# two ways a survey can be answered: (the way, said after "answered")
CHANNELS = [("online", "on a paper form"), ("by phone", "by mail"), ("by text message", "by email")]
# an actor that works online does not mail paper forms: an app asks in the app, a website or provider online
APP_CHANNELS = [("in the app", "by email"), ("by text message", "by email")]
ONLINE_CHANNELS = [("online", "by phone"), ("by text message", "by email")]


def _channels(case) -> list:
    who = f"{case.actor} {case.scene}"
    if re.search(r"\bapps?\b", case.actor):
        return APP_CHANNELS
    if re.search(r"\b(online|internet|website|streaming)\b", who):
        return ONLINE_CHANNELS
    return CHANNELS
TURNOUT = (20, 25, 30, 40, 50, 60, 75, 80)
SPLIT = (20, 25, 30, 35, 40, 45)
RATE_A = (55, 60, 65, 70, 75, 80)
RATE_B = (20, 25, 30, 35, 40, 45)


def _people(case) -> bool:
    """People (who can answer a survey), not apples, hives or packages."""
    return case.roles["population"].kind.startswith("count.people")


def _say(trait: str) -> tuple[str, str]:
    """The trait after "to say they" and after "said they": "say their train is crowded" is already a saying."""
    if trait.startswith("say "):
        rest = trait[4:]
        return "say " + rest, "said " + rest
    return "say they " + trait, "said they " + trait


def conclusion_alt3(rng: random.Random, seed: int, *, case_id=None, sample=None, channel=None, turnout=None, split=None, rate_a=None, rate_b=None):
    """pct.conclusion as a survey answered two ways, in a scenario-library situation."""
    case = pick(rng, "survey", upto=WAVE, where=lambda c: _people(c) and (case_id is None or c.id == case_id))
    n = q(sample) if sample is not None else draw(rng, case, "sample")
    ways = _channels(case)
    ca, cb = ways[channel] if channel is not None else ways[rng.randrange(len(ways))]
    # every count the percents imply is a whole number of people: those who answered, those who answered each
    # way, and those in each group who gave the answer; and the trailing answer stays under half overall
    fair = []
    for t in TURNOUT:
        k = n * t / 100
        for s in SPLIT:
            a = k * s / 100
            if k.denominator != 1 or a.denominator != 1:
                continue
            for ra in RATE_A:
                for rb in RATE_B:
                    overall = (s * ra + (100 - s) * rb) / Q(100)
                    if (a * ra / 100).denominator == 1 and ((k - a) * rb / 100).denominator == 1 and overall < 50:
                        fair.append((t, s, ra, rb))
    if turnout is not None:
        fair = [(q(turnout), q(split), q(rate_a), q(rate_b))]
    if not fair:
        raise ItemError("no whole-number split of this sample")
    t, s, ra, rb = fair[rng.randrange(len(fair))]
    overall = (s * ra + (100 - s) * rb) / Q(100)
    many = case.text["member_many"]
    Many = _cap(many)
    to_say, said = _say(case.text["trait"])
    # the template's own survey sentence, not the case's setup: the setup says how the case gathered its data
    # (an interview, a measurement), which a survey answered two ways would contradict
    stem = (f"{_cap(case.actor)} selected {units.number(n)} {many} at random and asked each of them to answer a "
            f"survey, either {ca} or {cb}. Of the {many} "
            f"selected, {_p(t)}% answered the survey, and {_p(s)}% of those who answered did so {ca}. Of the "
            f"{many} who answered {ca}, {_p(ra)}% {said}, and of the {many} who answered {cb}, {_p(rb)}% {said}. "
            f"Based on this information, which of the following is an accurate conclusion?")
    key = f"{Many} who answered {ca} were more likely than {many} who answered {cb} to {to_say}."
    pool = {
        "all_had_answered": (f"extended a result about the {many} who answered to the {many} who did not "
                             "answer",
                             f"If all of the {many} selected had answered, more than half of them would have "
                             f"{said}."),
        "one_channel_for_all": (f"assumed the {_p(ra)}% rate among the {many} who answered {ca} would hold for "
                                "everybody who answered",
                                f"If all of the {many} who answered had answered {ca}, more than half of them "
                                f"would have {said}."),
        "trait": ("invented a difference between the two groups that the survey collected no data on",
                  f"{Many} who answered {ca} were likely to be younger than {many} who answered {cb}."),
        "half_of_everybody": (f"read the two rates as shares of all the {many} rather than of the {many} who "
                              "answered each way",
                              f"More than half of all the {many} {case.text['trait']}."),
        "most_said_yes": (f"took the {_p(ra)}% among the {many} who answered {ca} as the share of everyone "
                          "who answered",
                          f"More than half of the {many} who answered {said}."),
        "most_one_way": (f"read the {_p(s)}% who answered {ca} as the larger share of those who answered",
                         f"More of the {many} who answered did so {ca} than {cb}."),
    }
    try:
        wrong = sentences(rng, key, pool)
    except ValueError as exc:
        raise ItemError(str(exc)) from None
    P = {"kind": "pct_conclusion_alt3", "many": many, "way_a": ca, "way_b": cb, "to_say": to_say,
         "rate_a": float(ra), "rate_b": float(rb), "split": float(s), "turnout": float(t),
         "sample": int(n), "case": case.id}
    rationale = (f"{_p(ra)}% of the {many} who answered {ca} and {_p(rb)}% of those who answered {cb} {said}, so "
                 f"the answer was more common among those who answered {ca}; overall "
                 f"{dec(overall, places_needed(overall, 2))}% of the {many} who answered {said}, which is not "
                 "a majority, and nothing is known about those who did not answer.")
    return text_mcq(CON_NAME, "reading a conclusion from percentages", "medium", seed, stem, key, wrong, rng,
                    rationale, params=P)
