"""Easy one-step inequality questions (math wave m1, work item B).

Modelled on the official easy items: 1.16 (needs at least N, already has M:
how many more), 1.10 (items sold in packages: the least number of packages)
and 1.7 (a per-unit amount and a limit: which inequality). Each one is a single
step with friendly numbers and a direct question, in a real situation.

Each template keeps its wrong answers as a named pool ({key: Mis}), so a caller
can name the three it wants with `wrongs=`. Nothing here is shared with an
older template: the scenes, names and pools are this file's own, so no older
template's rng stream or output can move.
"""

from __future__ import annotations

import math
import random

from ....exact import E
from ....item import Item, ItemError, Mis, gridin_mistakes
from .kit import FLIP, WORD, Q, num, rel, sent, term, text_choices, \
    value_choices

__all__ = ["shortfall_easy", "packages_easy", "per_unit_model_easy"]

EASY_WHO = ["Ines", "Marcus", "Nadia", "Ezra", "Aiko", "Kofi", "Rosa", "Theo",
            "Mia", "Ana"]


def _draw(rng: random.Random, spec) -> int:
    """A list is a choice; (lo, hi) is inclusive; (lo, stop, step) is a range."""
    if isinstance(spec, list):
        return rng.choice(spec)
    if len(spec) == 3:
        return rng.randrange(*spec)
    return rng.randint(spec[0], spec[1])


def _pick(pool: dict, wrongs, rng: random.Random) -> list:
    if wrongs is not None:
        missing = [w for w in wrongs if w not in pool]
        if missing:
            raise ItemError(f"no such wrong answer in the pool: {missing}")
        return [pool[w] for w in wrongs]
    keys = list(pool)
    rng.shuffle(keys)
    return [pool[k] for k in keys]


# ------------------------------------------- ineq.whole_number_bound_easy1

SHORTFALL_SCENES = {
    "volunteer": dict(
        need=(40, 100, 5), unit="hours",
        stem="To earn a community service award, a student must complete at "
             "least {need} hours of volunteer work. {who} has completed {have} "
             "hours so far. What is the minimum number of additional hours of "
             "volunteer work {who} must complete to earn the award?"),
    "reading": dict(
        need=(300, 1000, 50), unit="pages",
        stem="A summer reading challenge asks each participant to read at "
             "least {need} pages. {who} has read {have} pages. What is the "
             "least number of additional pages {who} must read to meet the "
             "challenge?"),
    "bicycle": dict(
        need=(150, 600, 10), unit="dollars",
        stem="{who} is saving money to buy a bicycle that costs ${need}. So "
             "far, {who} has saved ${have}. What is the least amount of money, "
             "in dollars, {who} still needs to save to have enough to buy the "
             "bicycle?"),
    "credits": dict(
        need=(22, 28), unit="credits",
        stem="A high school requires students to earn at least {need} credits "
             "to graduate. {who} has earned {have} credits. What is the "
             "minimum number of additional credits {who} must earn to "
             "graduate?"),
    "practice": dict(
        need=(120, 300, 10), unit="minutes",
        stem="A piano teacher asks each student to practice for at least "
             "{need} minutes this week. By Thursday, {who} has practiced for "
             "{have} minutes. What is the minimum number of additional minutes "
             "{who} must practice this week to meet the teacher's request?"),
    "petition": dict(
        need=(500, 2000, 50), unit="signatures",
        stem="A petition needs at least {need} signatures to put a proposal on "
             "the town ballot. Volunteers have collected {have} signatures. "
             "How many more signatures, at minimum, do the volunteers need to "
             "collect?"),
    "seedlings": dict(
        need=(200, 900, 25), unit="seedlings",
        stem="A farm plans to plant at least {need} tomato seedlings this "
             "spring. Workers have already planted {have} of them. What is the "
             "least number of additional tomato seedlings the workers must "
             "plant?"),
    "study": dict(
        need=(60, 300, 10), unit="participants",
        stem="A medical study requires data from at least {need} participants. "
             "The researchers have enrolled {have} participants so far. What "
             "is the minimum number of additional participants the "
             "researchers must enroll?"),
    "walk": dict(
        need=(50, 200, 10), unit="miles",
        stem="Members of a walking club have pledged to walk a combined total "
             "of at least {need} miles this month. So far, they have walked "
             "{have} miles. What is the minimum number of additional miles the "
             "members must walk this month to keep their pledge?"),
}


def shortfall_easy(rng: random.Random, seed: int, *, scene=None, need=None,
                   have=None, who=None, wrongs=None) -> Item:
    """have + n ≥ need: the least whole n (official 1.16)."""
    scene = scene or rng.choice(list(SHORTFALL_SCENES))
    d = SHORTFALL_SCENES[scene]
    need = int(need if need is not None else _draw(rng, d["need"]))
    have = int(have if have is not None else
               rng.randint(max(1, need // 4), need - max(2, need // 10)))
    if not 0 < have < need:
        raise ItemError("what is still needed has to be a positive amount")
    if 2 * have == need:
        raise ItemError("the amount done would equal the amount still needed")
    key = E(need - have)
    pool = {
        "have": Mis("reported the amount already accounted for rather than "
                    "what is still needed", E(have)),
        "sum": Mis("added the two given amounts instead of subtracting them",
                   E(need + have)),
        "need": Mis("left the amount already accounted for out of the "
                    "subtraction", E(need)),
    }
    who = who or rng.choice(EASY_WHO)
    stem = sent(d["stem"].format(need=num(need), have=num(have), who=who))
    rationale = (f"The amount n still needed has to satisfy {num(have)} + n ≥ "
                 f"{num(need)}, so n ≥ {num(need)} − {num(have)} = "
                 f"{num(need - have)}. The minimum is {num(need - have)} "
                 f"{d['unit']}.")
    P = {"kind": "ineq_easy_shortfall", "need": need, "have": have,
         "scene": scene}
    ch, tex, wh, letter = value_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.whole_number_bound_easy1", "a whole-number bound", "easy",
                seed, stem, "mcq", key, letter, rationale, ch, wh, tex,
                params=P)


# ------------------------------------------- ineq.whole_number_bound_easy2

PACKAGE_SCENES = {
    "vans": dict(
        need=(30, 120), size=[7, 8, 12, 15], packs="vans",
        stem="A school is taking {need} students on a field trip. Each van can "
             "carry {size} students. What is the minimum number of vans needed "
             "to carry all {need} students?"),
    "tennis": dict(
        need=(40, 150), size=[3, 4], packs="cans",
        stem="The organizers of a tennis tournament need {need} new tennis "
             "balls. Tennis balls are sold in cans of {size}. What is the "
             "least number of cans the organizers must buy?"),
    "pencils": dict(
        need=(50, 300), size=[10, 12, 24], packs="boxes",
        stem="A teacher needs {need} pencils for a test day. Pencils come in "
             "boxes of {size}. What is the minimum number of boxes of pencils "
             "the teacher should buy?"),
    "bandages": dict(
        need=(100, 600, 10), size=[20, 30, 40, 50], packs="boxes",
        stem="A first aid station at a marathon needs {need} bandages. The "
             "bandages are sold in boxes of {size}. What is the least number "
             "of boxes the station must order?"),
    "seeds": dict(
        need=(100, 500, 5), size=[25, 30, 40, 50], packs="packets",
        stem="A gardener wants to plant {need} lettuce seeds. Each packet of "
             "lettuce seeds contains {size} seeds. What is the minimum number "
             "of packets the gardener must buy?"),
    "paint": dict(
        need=(20, 90), size=[6, 8, 10, 12], packs="sets",
        stem="An art teacher needs {need} tubes of paint for a class mural. "
             "The tubes are sold in sets of {size}. What is the minimum number "
             "of sets the teacher must buy?"),
    "chairs": dict(
        need=(60, 250), size=[8, 10, 12, 15], packs="rows",
        stem="Chairs for a town meeting will be set up in rows of {size} "
             "chairs each. If {need} people are expected to attend, what is "
             "the least number of rows needed to give each person a chair?"),
    "eggs": dict(
        need=(50, 400), size=[12, 18, 30], packs="cartons",
        stem="A bakery needs {need} eggs for the day's orders. Eggs are "
             "delivered in cartons of {size}. What is the minimum number of "
             "cartons the bakery must order?"),
    "tubes": dict(
        need=(40, 200), size=[12, 24, 36], packs="racks",
        stem="A chemistry class needs {need} test tubes for a lab. The test "
             "tubes are stored in racks that each hold {size} tubes. What is "
             "the least number of full racks a lab assistant must bring to "
             "have enough test tubes?"),
}


def packages_easy(rng: random.Random, seed: int, *, scene=None, need=None,
                  size=None, wrongs=None) -> Item:
    """size·k ≥ need: the least whole k (official 1.10)."""
    scene = scene or rng.choice(list(PACKAGE_SCENES))
    d = PACKAGE_SCENES[scene]
    size = int(size if size is not None else _draw(rng, d["size"]))
    need = int(need if need is not None else _draw(rng, d["need"]))
    if need % size == 0:
        raise ItemError("an exact fit hides the rounding the item is about")
    if need < 2 * size:
        raise ItemError("the count has to need more than one package")
    count = math.ceil(Q(need, size))
    key = E(count)
    packs = d["packs"]
    pool = {
        "round_down": Mis("rounded the quotient down instead of up",
                          E(count - 1)),
        "items": Mis(f"gave the number of items needed rather than the number "
                     f"of {packs}", E(need)),
        "times": Mis(f"multiplied {num(need)} by {num(size)} instead of "
                     f"dividing", E(need * size)),
    }
    stem = sent(d["stem"].format(need=num(need), size=num(size)))
    rationale = (f"The number k of {packs} has to satisfy {num(size)}k ≥ "
                 f"{num(need)}. {num(count - 1)} {packs} hold only "
                 f"{num(size * (count - 1))}, and {num(count)} hold "
                 f"{num(size * count)}, so the least whole number is "
                 f"{num(count)}.")
    P = {"kind": "ineq_easy_packs", "need": need, "size": size, "scene": scene}
    return Item("ineq.whole_number_bound_easy2", "a whole-number bound", "easy",
                seed, stem, "spr", key, key.gridin(), rationale, params=P,
                spr_mistakes=gridin_mistakes(key, _pick(pool, wrongs, rng)))


# ------------------------------------------------ ineq.model_one_var_easy1

PER_UNIT_SCENES = {
    "elevator": dict(
        op="<=", var="b", cap=(1000, 3000, 100), rate=(20, 80, 5),
        amt="{rate} pounds", one="box",
        stem="A freight elevator can carry at most {cap} pounds. Each box "
             "loaded onto the elevator weighs {rate} pounds. Which inequality "
             "represents the number of boxes, {var}, the elevator can carry?"),
    "job": dict(
        op=">=", var="h", cap=(200, 600, 10), rate=(10, 20),
        amt="${rate}", one="hour",
        stem="{who} earns ${rate} per hour at a part-time job and wants to "
             "earn at least ${cap} this month. Which inequality represents the "
             "number of hours, {var}, {who} must work this month to meet this "
             "goal?"),
    "reading": dict(
        op=">=", var="d", cap=(200, 600, 25), rate=(15, 40, 5),
        amt="{rate} pages", one="day",
        stem="{who} reads {rate} pages each day. Which inequality represents "
             "the number of days, {var}, {who} must read to finish at least "
             "{cap} pages?"),
    "data": dict(
        op="<=", var="s", cap=(200, 800, 50), rate=(3, 8),
        amt="{rate} megabytes", one="song",
        stem="Each song {who} downloads uses {rate} megabytes of data, and "
             "{who}'s phone plan allows at most {cap} megabytes of data this "
             "month. Which inequality represents the number of songs, {var}, "
             "{who} can download this month?"),
    "fertilizer": dict(
        op="<=", var="r", cap=(200, 900, 20), rate=(10, 30),
        amt="{rate} pounds", one="row",
        stem="A farmer has at most {cap} pounds of fertilizer, and each row of "
             "corn needs {rate} pounds of fertilizer. Which inequality "
             "represents the number of rows of corn, {var}, the farmer can "
             "fertilize?"),
    "running": dict(
        op=">=", var="n", cap=(40, 120, 5), rate=(3, 8),
        amt="{rate} miles", one="run",
        stem="A runner's training plan calls for running at least {cap} miles "
             "this month. If each of the runner's runs is {rate} miles long, "
             "which inequality represents the number of runs, {var}, the "
             "runner must complete this month to follow the plan?"),
    "museum": dict(
        op="<=", var="t", cap=(150, 500, 10), rate=(12, 25),
        amt="${rate}", one="ticket",
        stem="Tickets to an art museum cost ${rate} each. Which inequality "
             "represents the number of tickets, {var}, a school group can buy "
             "if it spends no more than ${cap} on tickets?"),
    "food_drive": dict(
        op=">=", var="x", cap=(500, 2000, 100), rate=(20, 48, 4),
        amt="{rate} cans", one="box",
        stem="A food drive has a goal of collecting at least {cap} cans of "
             "food. Each full donation box holds {rate} cans. Which inequality "
             "represents the number of full boxes, {var}, the food drive must "
             "collect to meet its goal?"),
}


def per_unit_model_easy(rng: random.Random, seed: int, *, scene=None, rate=None,
                        cap=None, who=None, wrongs=None) -> Item:
    """rate·v against a cap or a goal: which inequality (official 1.7)."""
    scene = scene or rng.choice(list(PER_UNIT_SCENES))
    d = PER_UNIT_SCENES[scene]
    op, var = d["op"], d["var"]
    rate = int(rate if rate is not None else _draw(rng, d["rate"]))
    cap = int(cap if cap is not None else _draw(rng, d["cap"]))
    if rate < 2 or cap <= 2 * rate:
        raise ItemError("the limit has to allow several units")
    key = rel(term(rate, var), op, num(cap))
    limit = "a maximum" if op == "<=" else "a minimum"
    other = "a minimum" if op == "<=" else "a maximum"
    pool = {
        "flip": Mis(f"read the limit as {other} instead of {limit}",
                    rel(term(rate, var), FLIP[op], num(cap))),
        "added": Mis(f"added the amount for one {d['one']} instead of "
                     f"multiplying it by the number of them",
                     rel(f"{var} + {num(rate)}", op, num(cap))),
        "swapped": Mis("attached the total to the variable and put the amount "
                       f"for one {d['one']} on the other side",
                       rel(term(cap, var), op, num(rate))),
        "swapped_flip": Mis("attached the total to the variable and read the "
                            f"limit as {other} instead of {limit}",
                            rel(term(cap, var), FLIP[op], num(rate))),
    }
    who = who or rng.choice(EASY_WHO)
    stem = sent(d["stem"].format(rate=num(rate), cap=num(cap), var=var,
                                 who=who))
    each = d["amt"].format(rate=num(rate))
    rationale = (f"At {each} for each {d['one']}, {var} of them come to "
                 f"{term(rate, var)} in all, and that total has to be "
                 f"{WORD[op]} {num(cap)}, so {key}.")
    P = {"kind": "ineq_easy_model_one", "rate": rate, "cap": cap, "op": op,
         "var": var, "scene": scene}
    ch, wh, letter = text_choices(key, _pick(pool, wrongs, rng), rng)
    return Item("ineq.model_one_var_easy1", "modelling a constraint", "easy",
                seed, stem, "mcq", E(0), letter, rationale, ch, wh, list(ch),
                params=P)
