"""Wave m2: hard questions of kinds the topic could only ask at medium or easy.

The official hard items (3.1 to 3.9) ask more than one reading of a table:

* `conditional_hard1` (tier variant of `prob.two_way.conditional`, after 3.6
  and 3.7): a conditional read off a yes-or-no table with counts in the
  hundreds, answered only as a rounded percent or as the closest of four
  decimals, with no totals printed (as in 3.6), so the condition group
  has to be added up first.
* `fill_then_conditional` (new kind, after 3.2 and 1.5): one cell of the table
  is a question mark and the stem states the grand total, so the missing count
  is found first and the conditional probability second.
* `reverse_conditional` (new kind, after 3.2 and 3.9): no table; two group
  sizes and P(B | A) are stated, and P(A | B) is asked. The overlap is the
  stated probability times the first group, and the answer divides it by the
  second group.
* `count_from_prob_hard1` (tier variant of `prob.count_from_prob`, after 3.4):
  the population at two dates, a probability about the later one, and a count
  rounded to the nearest whole number. The earlier figure is there to be
  ignored.
* `missing_event_cell` (new kind, after 3.2): the unknown x sits inside the
  event itself, so the stated probability is x over a total that also holds
  x, and the student solves x / (x + r) = p.

Nothing here touches a scenario, pool or helper an existing template uses:
the two-way scenarios are built with `world._ctx` and `cat` and never
`_add`ed, so `TWO_WAY` and every old template's draws are unchanged. Only the
pure value constructors in `values` and the `Table`/`Event`/`meet`
arithmetic in `world` are shared, and neither holds state.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError
from ..values import (count as COUNT, decimal, grid, griddable, mcq, percent, pick,
                      ratio, reduced, snap, spr, unambiguous)
from ..world import Event, Table, _ctx, cat, meet

GRID_NOTE = " (Express your answer as a decimal or fraction, not as a percent.)"


def _gridok(v) -> bool:
    """`values.griddable`, guarded. `values.grid` passes places=None to `dec`
    for a terminating decimal longer than eight places (1/512), which raises
    TypeError rather than ItemError; that is the known pre-existing fault
    behind prob.two_way.joint at seed 15090, left alone there (rule 1) and
    caught here. Such a value is not enterable anyway."""
    try:
        return griddable(v)
    except TypeError:
        return False


def _render(num, den, surface: str, places: int = 0):
    """A (numerator, denominator) pair as the page prints it. `places` is
    always given explicitly: `values.dec` has no default for it."""
    if den == 0:
        raise ItemError("a probability with an empty denominator")
    if surface == "ratio":
        return ratio(num, den)
    if surface == "reduced":
        return reduced(Q(num, den))
    if surface == "decimal":
        return decimal(Q(num, den), places)
    if surface == "percent":
        return percent(Q(num, den), places)
    raise ItemError(f"no surface named {surface!r}")


def _order(pool: dict, prefer: list[str]) -> list[str]:
    return [k for k in prefer if k in pool] + [k for k in pool if k not in prefer]


def _balanced(rng: random.Random, key, mistakes, must=()):
    """Three named mistakes chosen so the key lands on a letter drawn evenly.

    The options print in ascending order, and several of these pools sit
    mostly on one side of the key (dividing by the grand total always gives
    less than dividing by a part of it). So the key's position is drawn
    first, A to D alike, and that many named mistakes below the key and the
    rest above it are taken, each side in the pool's own order. A draw whose
    pool cannot fill the drawn position is refused and redrawn: every option
    still names its misconception, nothing is padded and nothing is shuffled
    out of order. Names in `must` print whenever they are usable.
    """
    seen, below, above, fixed = {key}, [], [], []
    for why, v in mistakes:
        if v is None or v in seen or float(v) <= 0 or v.form != key.form:
            continue
        seen.add(v)
        side = below if float(v) < float(key) else above
        (fixed if why in must else side).append((why, v))
    pos = rng.randrange(4)
    lo = [m for m in fixed if float(m[1]) < float(key)]
    hi = [m for m in fixed if float(m[1]) > float(key)]
    need_lo, need_hi = pos - len(lo), 3 - pos - len(hi)
    if need_lo < 0 or need_hi < 0 or len(below) < need_lo or len(above) < need_hi:
        raise ItemError("the named mistakes cannot put the key at the drawn letter")
    return fixed + below[:need_lo] + above[:need_hi]


def _closest_ok(exact: Q, item) -> None:
    """A "closest to" page needs one printed option strictly nearest the exact
    value; the student compares against the four numbers on the page."""
    vals = [Q(ch.replace(",", "")) for ch in item.choices]
    ki = "ABCD".index(item.answer)
    d = abs(vals[ki] - exact)
    if any(abs(v - exact) <= d for i, v in enumerate(vals) if i != ki):
        raise ItemError("two printed options are equally close to the exact value")


# ================================================================ scenarios
#
# Ten tables of the kind the hard items print: two yes-or-no questions asked
# of everyone, or a yes-or-no question against a short list of groups. Each
# has two intros, one that states the grand total (for the missing-count
# question, which needs it) and one that does not (for the others, where a
# stated total would hand over the sum the student is meant to make).

SCEN = {}
PLAIN = {}      # key -> intro without the grand total
ALSO = {}       # key -> the event axes on which "also" reads naturally


def _scen(key, intro_total, intro_plain, unit, units, rows, cols, lo, hi, also=(),
          row_head=""):
    # an SAT stem always points the student at the table it prints
    if "table" not in intro_total:
        intro_total += " The table summarizes the results."
    if "table" not in intro_plain:
        intro_plain += " The table summarizes the results."
    c = _ctx(key, intro_total, unit, units,
             f"If one of these {units} is selected at random,", f"the selected {unit}",
             rows, cols, lo=lo, hi=hi, row_head=row_head)
    SCEN[key], PLAIN[key], ALSO[key] = c, intro_plain, also


_scen("library",
      "A public library asked each of the {n} people who visited on one Saturday "
      "whether they borrowed a book and whether they used a computer. The results "
      "are summarized in the table.",
      "A public library asked each person who visited on one Saturday whether they "
      "borrowed a book and whether they used a computer. The results are summarized "
      "in the table.",
      "visitor", "visitors",
      [cat("Borrowed a book", "a visitor who borrowed a book", "borrowed a book",
           "visitors who borrowed a book", "borrowed a book"),
       cat("Did not borrow a book", "a visitor who did not borrow a book",
           "did not borrow a book", "visitors who did not borrow a book",
           "did not borrow a book")],
      [cat("Used a computer", "a visitor who used a computer", "used a computer",
           "visitors who used a computer", "used a computer"),
       cat("Did not use a computer", "a visitor who did not use a computer",
           "did not use a computer", "visitors who did not use a computer",
           "did not use a computer")],
      15, 260, also=("row", "col"))

_scen("clinic",
      "A health clinic recorded, for each of the {n} patients it saw in October, "
      "whether the patient received a flu vaccine and whether the patient had a "
      "checkup.",
      "A health clinic recorded, for each patient it saw in October, whether the "
      "patient received a flu vaccine and whether the patient had a checkup.",
      "patient", "patients",
      [cat("Received a flu vaccine", "a patient who received a flu vaccine",
           "received a flu vaccine", "patients who received a flu vaccine",
           "received a flu vaccine"),
       cat("Did not receive a flu vaccine",
           "a patient who did not receive a flu vaccine",
           "did not receive a flu vaccine",
           "patients who did not receive a flu vaccine",
           "did not receive a flu vaccine")],
      [cat("Had a checkup", "a patient who had a checkup", "had a checkup",
           "patients who had a checkup", "had a checkup"),
       cat("Did not have a checkup", "a patient who did not have a checkup",
           "did not have a checkup", "patients who did not have a checkup",
           "did not have a checkup")],
      20, 400, also=("row", "col"))

_scen("trial",
      "An agricultural researcher divided a field into {n} plots and recorded "
      "whether each plot was irrigated and whether its harvest met the yield "
      "target.",
      "An agricultural researcher recorded whether each plot in a field trial was "
      "irrigated and whether its harvest met the yield target.",
      "plot", "plots",
      [cat("Irrigated", "a plot that was irrigated", "was irrigated",
           "plots that were irrigated", "were irrigated"),
       cat("Not irrigated", "a plot that was not irrigated", "was not irrigated",
           "plots that were not irrigated", "were not irrigated")],
      [cat("Met the yield target", "a plot that met the yield target",
           "met the yield target", "plots that met the yield target",
           "met the yield target"),
       cat("Did not meet the yield target", "a plot that did not meet the yield target",
           "did not meet the yield target", "plots that did not meet the yield target",
           "did not meet the yield target")],
      4, 60, also=("col",))

_scen("festival",
      "Organizers of a music festival asked each of the {n} ticket holders whether "
      "they bought a meal plan and whether they camped on site.",
      "Organizers of a music festival asked every ticket holder whether they bought "
      "a meal plan and whether they camped on site.",
      "ticket holder", "ticket holders",
      [cat("Bought a meal plan", "a ticket holder who bought a meal plan",
           "bought a meal plan", "ticket holders who bought a meal plan",
           "bought a meal plan"),
       cat("Did not buy a meal plan", "a ticket holder who did not buy a meal plan",
           "did not buy a meal plan", "ticket holders who did not buy a meal plan",
           "did not buy a meal plan")],
      [cat("Camped on site", "a ticket holder who camped on site", "camped on site",
           "ticket holders who camped on site", "camped on site"),
       cat("Did not camp on site", "a ticket holder who did not camp on site",
           "did not camp on site", "ticket holders who did not camp on site",
           "did not camp on site")],
      30, 900, also=("row", "col"))

_scen("transit",
      "A city transportation office surveyed {n} commuters about whether they own a "
      "car and whether they rode the subway last week.",
      "A city transportation office surveyed a group of commuters about whether they "
      "own a car and whether they rode the subway last week.",
      "commuter", "commuters",
      [cat("Owns a car", "a commuter who owns a car", "owns a car",
           "commuters who own a car", "own a car"),
       cat("Does not own a car", "a commuter who does not own a car",
           "does not own a car", "commuters who do not own a car",
           "do not own a car")],
      [cat("Rode the subway last week", "a commuter who rode the subway last week",
           "rode the subway last week", "commuters who rode the subway last week",
           "rode the subway last week"),
       cat("Did not ride the subway last week",
           "a commuter who did not ride the subway last week",
           "did not ride the subway last week",
           "commuters who did not ride the subway last week",
           "did not ride the subway last week")],
      40, 600, also=("row", "col"))

_scen("museum",
      "A science museum recorded whether each of the {n} visitors on one Sunday was "
      "a member and whether the visitor bought a planetarium ticket.",
      "A science museum recorded whether each visitor on one Sunday was a member and "
      "whether the visitor bought a planetarium ticket.",
      "visitor", "visitors",
      [cat("Member", "a visitor who is a member", "is a member",
           "visitors who are members", "are members"),
       cat("Nonmember", "a visitor who is a nonmember", "is a nonmember",
           "visitors who are nonmembers", "are nonmembers")],
      [cat("Bought a planetarium ticket", "a visitor who bought a planetarium ticket",
           "bought a planetarium ticket", "visitors who bought a planetarium ticket",
           "bought a planetarium ticket"),
       cat("Did not buy a planetarium ticket",
           "a visitor who did not buy a planetarium ticket",
           "did not buy a planetarium ticket",
           "visitors who did not buy a planetarium ticket",
           "did not buy a planetarium ticket")],
      20, 500, also=("col",))

_scen("gym",
      "A fitness center surveyed {n} of its members about whether they take group "
      "classes and whether they use the pool.",
      "A fitness center surveyed some of its members about whether they take group "
      "classes and whether they use the pool.",
      "member", "members",
      [cat("Takes group classes", "a member who takes group classes",
           "takes group classes", "members who take group classes",
           "take group classes"),
       cat("Does not take group classes", "a member who does not take group classes",
           "does not take group classes", "members who do not take group classes",
           "do not take group classes")],
      [cat("Uses the pool", "a member who uses the pool", "uses the pool",
           "members who use the pool", "use the pool"),
       cat("Does not use the pool", "a member who does not use the pool",
           "does not use the pool", "members who do not use the pool",
           "do not use the pool")],
      15, 300, also=("row", "col"))

_scen("factory",
      "A quality inspector checked each of the {n} parts a factory made on one day "
      "and recorded which shift made the part and whether the part passed "
      "inspection.",
      "A quality inspector checked every part a factory made on one day and "
      "recorded which shift made the part and whether the part passed inspection.",
      "part", "parts",
      [cat("Passed inspection", "a part that passed inspection", "passed inspection",
           "parts that passed inspection", "passed inspection"),
       cat("Failed inspection", "a part that failed inspection", "failed inspection",
           "parts that failed inspection", "failed inspection")],
      [cat("Morning shift", "a part made on the morning shift",
           "was made on the morning shift", "parts made on the morning shift",
           "were made on the morning shift"),
       cat("Afternoon shift", "a part made on the afternoon shift",
           "was made on the afternoon shift", "parts made on the afternoon shift",
           "were made on the afternoon shift"),
       cat("Night shift", "a part made on the night shift",
           "was made on the night shift", "parts made on the night shift",
           "were made on the night shift")],
      10, 300, also=("row",))

_scen("jobs",
      "A high school surveyed {n} students in grades 10 through 12 about whether "
      "they have a part-time job. The results are shown in the table.",
      "A high school surveyed students in grades 10 through 12 about whether they "
      "have a part-time job. The results are shown in the table.",
      "student", "students",
      [cat("Grade 10", "a student in grade 10", "is in grade 10",
           "students in grade 10", "are in grade 10"),
       cat("Grade 11", "a student in grade 11", "is in grade 11",
           "students in grade 11", "are in grade 11"),
       cat("Grade 12", "a student in grade 12", "is in grade 12",
           "students in grade 12", "are in grade 12")],
      [cat("Has a part-time job", "a student who has a part-time job",
           "has a part-time job", "students who have a part-time job",
           "have a part-time job"),
       cat("Does not have a part-time job",
           "a student who does not have a part-time job",
           "does not have a part-time job",
           "students who do not have a part-time job",
           "do not have a part-time job")],
      10, 120, also=("col",), row_head="Grade")

_scen("ferry",
      "A ferry company recorded, for each of the {n} passengers who sailed on one "
      "day, the type of ticket and whether the passenger brought a vehicle.",
      "A ferry company recorded, for each passenger who sailed on one day, the type "
      "of ticket and whether the passenger brought a vehicle.",
      "passenger", "passengers",
      [cat("Round-trip ticket", "a passenger with a round-trip ticket",
           "has a round-trip ticket", "passengers with a round-trip ticket",
           "have a round-trip ticket"),
       cat("One-way ticket", "a passenger with a one-way ticket",
           "has a one-way ticket", "passengers with a one-way ticket",
           "have a one-way ticket")],
      [cat("Brought a vehicle", "a passenger who brought a vehicle",
           "brought a vehicle", "passengers who brought a vehicle",
           "brought a vehicle"),
       cat("Did not bring a vehicle", "a passenger who did not bring a vehicle",
           "did not bring a vehicle", "passengers who did not bring a vehicle",
           "did not bring a vehicle")],
      20, 400, also=("col",))


def _pick_ctx(rng, scenario):
    return SCEN[scenario] if scenario else SCEN[rng.choice(sorted(SCEN))]


def _sides(c, T, cd_axis, cd_idx, ev_idx, rng):
    """The condition (one category on cd_axis) and the event (one category on
    the other axis), as printed categories and as cell sets."""
    cd_sels = c.rows if cd_axis == "row" else c.cols
    ev_sels = c.cols if cd_axis == "row" else c.rows
    cd_idx = rng.randrange(len(cd_sels)) if cd_idx is None else cd_idx
    ev_idx = rng.randrange(len(ev_sels)) if ev_idx is None else ev_idx
    cd, ev = cd_sels[cd_idx], ev_sels[ev_idx]
    G = Event(rows=cd.idx) if cd_axis == "row" else Event(cols=cd.idx)
    E = Event(cols=ev.idx) if cd_axis == "row" else Event(rows=ev.idx)
    return cd, ev, G, E, cd_idx, ev_idx


def _two_way_params(kind, c, T, E, G, surface, places, **extra):
    P = {"kind": kind, "scenario": c.key, "cells": [list(r) for r in T.cells],
         "ev_rows": None if E.rows is None else list(E.rows),
         "ev_cols": None if E.cols is None else list(E.cols),
         "gv_rows": None if G.rows is None else list(G.rows),
         "gv_cols": None if G.cols is None else list(G.cols),
         "surface": surface, "places": places}
    P.update(extra)
    return P


def _cond_pool(c, T, cd, ev, G, E, cd_axis, num, den):
    """The conditional's named wrong answers, mistake for mistake the parent's
    (`twoway._conditional`), as (reason, (numerator, denominator))."""
    N, n_ev = T.total, T.count(E)
    pool = {
        "joint": (f"divided by all {N:,} {c.units} instead of by the {den:,} {cd.g}",
                  (num, N)),
        "reverse": (f"divided by the number of {ev.g} instead of by the number of "
                    f"{cd.g} (the conditional the other way round)", (num, n_ev)),
        "event_over_grand": (f"used the number of {ev.g} over all {N:,} {c.units}, "
                             f"ignoring the condition", (n_ev, N)),
        "cond_over_grand": (f"found the probability of the condition itself, that "
                            f"the {c.unit} {cd.p}", (den, N)),
        "complement_in": (f"counted the {den - num:,} {cd.g} outside the {ev.label} "
                          f"{'column' if cd_axis == 'row' else 'row'} instead of the "
                          f"{num:,} inside it", (den - num, den)),
    }
    ev_sels = c.cols if cd_axis == "row" else c.rows
    for i, other in enumerate(ev_sels):
        if other.idx == ev.idx:
            continue
        o = Event(cols=other.idx) if cd_axis == "row" else Event(rows=other.idx)
        k = T.count(meet(o, G))
        if len(ev_sels) > 2:
            pool[f"other{i}"] = (f"read the {other.label} count rather than the "
                                 f"{ev.label} count", (k, den))
        pool[f"over_other{i}"] = (f"divided by the {other.label} count in the group "
                                  f"instead of by the total for the {cd.g}", (num, k))
    cd_sels = c.rows if cd_axis == "row" else c.cols
    for i, other in enumerate(cd_sels):
        if other.idx == cd.idx:
            continue
        o = Event(rows=other.idx) if cd_axis == "row" else Event(cols=other.idx)
        pool[f"in{i}"] = (f"answered the question for the {other.g} instead",
                          (T.count(meet(E, o)), T.count(o)))
    return pool


# ======================================== prob.two_way.conditional_hard1 (3.6, 3.7)

def conditional_hard1(rng: random.Random, seed: int, *, scenario=None, cells=None,
                      cd_axis=None, cd_idx=None, ev_idx=None, mode=None, frame=None,
                      margins=None, wrongs=None, tier="hard"):
    """P(A | B) from a table of counts in the hundreds, answered as a rounded
    percent or as the closest of four decimals; no totals are printed."""
    c = _pick_ctx(rng, scenario)
    if cells is None:
        cells = [[rng.randint(c.lo, c.hi) for _ in c.cols] for _ in c.rows]
    T = Table(cells)
    # no totals, as 3.6 prints none: the condition group is added up from its
    # cells before dividing. With totals printed this is the medium parent's
    # rounded draw, so the hard variant never prints them on a free draw.
    margins = False if margins is None else margins
    cd_axis = cd_axis or rng.choice(("row", "col"))
    cd, ev, G, E, cd_idx, ev_idx = _sides(c, T, cd_axis, cd_idx, ev_idx, rng)
    num, den, N = T.count(meet(E, G)), T.count(G), T.total
    if not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    mode = mode or rng.choice(("tenth", "tenth", "whole", "closest", "closest",
                               "closest"))
    v = Q(num, den)
    if mode in ("tenth", "whole"):
        surface, places = "percent", (1 if mode == "tenth" else 0)
        unambiguous(v * 100, Q(1, 10 ** places))
    else:
        surface, places = "decimal", 2
        unambiguous(v, Q(1, 100))

    the = f"the {c.unit}"
    ev_axis = "col" if cd_axis == "row" else "row"
    also = ev_axis in ALSO[c.key] and "not" not in ev.p.split()
    if mode == "tenth":
        frame = frame or "tenth"
        ask = (f"To the nearest tenth of a percent, what percent of the {cd.g} "
               f"{ev.plural()}?")
    elif mode == "whole":
        frame = frame or "whole"
        ask = f"Approximately what percent of the {cd.g} {ev.plural()}?"
    else:
        frame = frame or rng.choice(("one_of", "if_a", "given"))
        close = "which of the following is closest to the probability"
        if frame == "one_of":
            ask = (f"If one of the {cd.g} is selected at random, {close} that {the} "
                   f"{'also ' if also else ''}{ev.p}?")
        elif frame == "if_a":
            ask = (f"If {cd.n} is selected at random, {close} that {the} "
                   f"{'also ' if also else ''}{ev.p}?")
        elif frame == "given":
            ask = (f"If one of these {c.units} is selected at random, {close} of "
                   f"selecting {ev.n}, given that {the} {cd.p}?")
        else:
            raise ItemError(f"no frame named {frame!r}")
    stem = f"{PLAIN[c.key]} {ask}"

    pool = _cond_pool(c, T, cd, ev, G, E, cd_axis, num, den)
    if surface == "percent" and num < 100:
        pool["count_as_percent"] = (f"reported the count {num:,} itself as the "
                                    f"percent", (num, 100))
    if wrongs:
        order = wrongs
    else:
        head = ["joint", "reverse", "event_over_grand", "complement_in",
                "count_as_percent"]
        rng.shuffle(head)
        order = _order(pool, head + ["cond_over_grand"])
    key = _render(num, den, surface, places)
    mistakes = [(why, _render(a, b, surface, places))
                for why, (a, b) in pick(pool, order, wrongs) if b and a < b]
    P = _two_way_params("prob_cond_hard1", c, T, E, G, surface, places,
                        approx=mode == "closest", frame=frame)
    group = [T.cells[i][j] for i in range(T.nr) for j in range(T.nc)
             if (G.rows is None or i in G.rows) and (G.cols is None or j in G.cols)]
    added = f"{' + '.join(f'{g:,}' for g in group)} = {den:,} {cd.g}"
    if mode == "closest":
        rationale = (f"There are {added}, and {num:,} of them {ev.plural()}. "
                     f"{num:,}/{den:,} is about {float(v):.4f}, which is closest to "
                     f"{key.plain()}.")
    else:
        rationale = (f"There are {added}, and {num:,} of them {ev.plural()}. "
                     f"{num:,}/{den:,} is about {float(v * 100):.3f}%, which is "
                     f"{key.plain()} to the nearest "
                     f"{'tenth of a percent' if places else 'whole percent'}.")
    table = T.printed(c, margins=margins)
    if not wrongs:
        mistakes = _balanced(rng, key, mistakes)
    item = mcq("prob.two_way.conditional_hard1", "two-way table", tier, seed, stem, key,
               mistakes, rng, rationale, params=P, table=table)
    if mode == "closest":
        _closest_ok(v, item)
    return item


# ============================ prob.two_way.fill_then_conditional (3.2, 1.5, 3.9)

def fill_then_conditional(rng: random.Random, seed: int, *, scenario=None, cells=None,
                          cd_axis=None, cd_idx=None, ev_idx=None, hide=None,
                          surface=None, frame=None, fmt=None, wrongs=None,
                          tier="hard"):
    """One cell is a question mark and the stem states the grand total; the
    conditional probability asked needs that cell."""
    c = _pick_ctx(rng, scenario)
    if cells is None:
        cells = [[rng.randint(c.lo, c.hi) for _ in c.cols] for _ in c.rows]
    T = Table(cells)
    cd_axis = cd_axis or rng.choice(("row", "col"))
    cd, ev, G, E, cd_idx, ev_idx = _sides(c, T, cd_axis, cd_idx, ev_idx, rng)
    in_group = [(i, j) for i in range(T.nr) for j in range(T.nc)
                if (G.rows is None or i in G.rows) and (G.cols is None or j in G.cols)]
    hr, hc = tuple(hide) if hide else rng.choice(in_group)
    if (hr, hc) not in in_group:
        raise ItemError("the hidden cell must lie in the condition group, or the "
                        "question would not need it")
    x = T.cells[hr][hc]
    num, den, N = T.count(meet(E, G)), T.count(G), T.total
    if not 0 < num < den or x < 1:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    in_event = (E.rows is None or hr in E.rows) and (E.cols is None or hc in E.cols)
    if fmt is None:
        fmt = "spr" if _gridok(Q(num, den)) and rng.random() < 0.5 else "mcq"
    if fmt == "spr":
        surface = "reduced"
        if not _gridok(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
    surface = surface or rng.choice(("ratio", "reduced", "reduced", "decimal"))
    places = 0
    if surface == "decimal":
        v = Q(num, den)
        places = next((p for p in (1, 2) if (v * 10 ** p).denominator == 1), None)
        if places is None:
            surface = "reduced"
            places = 0
    frames = ["one_of", "given"] + (["fraction"] if surface != "decimal" else [])
    frame = frame or rng.choice(frames)
    the = f"the {c.unit}"
    if frame == "one_of":
        ask = (f"If one of the {cd.g} is selected at random, what is the probability "
               f"that {the} {ev.p}?")
    elif frame == "given":
        ask = (f"If one of these {c.units} is selected at random, what is the "
               f"probability of selecting {ev.n}, given that {the} {cd.p}?")
    elif frame == "fraction":
        ask = f"What fraction of the {cd.g} {ev.plural()}?"
    else:
        raise ItemError(f"no frame named {frame!r}")
    intro = c.intro.format(n=f"{N:,}")
    stem = (f"{intro} One of the counts in the table is missing and is shown as a "
            f"question mark. {ask}")

    pool = _cond_pool(c, T, cd, ev, G, E, cd_axis, num, den)
    if not in_event:
        # the missing count is in the group but not in the event, so a student
        # who skips it keeps the right numerator over too small a total
        pool["left_out"] = (f"left the missing count out of the total for the {cd.g}, "
                            f"dividing by {den - x:,} instead of {den:,}",
                            (num, den - x))
    if wrongs:
        order = wrongs
    else:
        head = ["left_out", "joint", "reverse", "complement_in", "event_over_grand"]
        rng.shuffle(head)
        order = _order(pool, head)
    mistakes = [(why, _render(a, b, surface, places))
                for why, (a, b) in pick(pool, order, wrongs) if b and 0 < a < b]
    key = _render(num, den, surface, places)
    P = _two_way_params("prob_fill_conditional", c, T, E, G, surface, places,
                        hidden=[hr, hc], total=N)
    printed_sum = N - x
    rationale = (f"The printed counts add to {printed_sum:,}, so the missing count is "
                 f"{N:,} − {printed_sum:,} = {x:,}. Then there are {den:,} {cd.g}, "
                 f"and {num:,} of them {ev.plural()}, so the "
                 f"{'fraction' if frame == 'fraction' else 'probability'} is "
                 f"{key.plain() if fmt == 'mcq' else grid(Q(num, den))}.")
    table = T.printed(c, margins=False, hide=(hr, hc), mark="?")
    name = "prob.two_way.fill_then_conditional"
    # drawn for both formats, so a refused draw is refused whatever its format
    # and the grid-in share stays the share `fmt` was drawn with
    chosen = mistakes if wrongs else _balanced(rng, key, mistakes)
    if fmt == "spr":
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, den),
                   rationale, params=P, table=table, mistakes=mistakes)
    mistakes = chosen
    return mcq(name, "two-way table", tier, seed, stem, key, mistakes, rng, rationale,
               params=P, table=table)


# ================================================ prob.reverse_conditional (3.2, 3.9)

class RCtx:
    """Two overlapping groups drawn from one population.

    `intro` takes {first} and {second}, each "<count> <group>", so the order
    the groups are introduced in is free. Each group is (g, p, pl): the plural
    group noun the stem names it by, and the singular and plural predicates.
    The group noun is printed right after its count, which is what lets the
    option check find each group's size on the page.
    """

    def __init__(self, key, intro, both, unit, a, b, lo, hi):
        self.key, self.intro, self.both, self.unit = key, intro, both, unit
        self.a, self.b, self.lo, self.hi = a, b, lo, hi


REV = {c.key: c for c in [
    RCtx("school", "This year, a high school has {first} and {second}.",
         "Some students take both subjects.", "student",
         ("chemistry students", "takes chemistry", "take chemistry"),
         ("physics students", "takes physics", "take physics"), 40, 400),
    RCtx("gym", "A fitness center has {first} and {second}.",
         "Some members do both.", "member",
         ("members who use the pool", "uses the pool", "use the pool"),
         ("members who take a yoga class", "takes a yoga class",
          "take a yoga class"), 60, 600),
    RCtx("bakery", "On Saturday, a bakery had {first} and {second}.",
         "Some customers bought both.", "customer",
         ("customers who bought bread", "bought bread", "bought bread"),
         ("customers who bought a pastry", "bought a pastry", "bought a pastry"),
         40, 360),
    RCtx("clinic", "Last year, a clinic treated {first} and {second}.",
         "Some patients have both conditions.", "patient",
         ("patients with allergies", "has allergies", "have allergies"),
         ("patients with asthma", "has asthma", "have asthma"), 60, 700),
    RCtx("music", "A music school has {first} and {second}.",
         "Some students do both.", "student",
         ("students who play piano", "plays piano", "play piano"),
         ("students who sing in a choir", "sings in a choir", "sing in a choir"),
         40, 300),
    RCtx("cruise", "On one cruise, there were {first} and {second}.",
         "Some passengers booked both.", "passenger",
         ("passengers who booked a city tour", "booked a city tour",
          "booked a city tour"),
         ("passengers who booked a snorkeling trip", "booked a snorkeling trip",
          "booked a snorkeling trip"), 60, 800),
    RCtx("library", "Last month, a library had {first} and {second}.",
         "Some members borrowed both.", "member",
         ("members who borrowed an e-book", "borrowed an e-book",
          "borrowed an e-book"),
         ("members who borrowed an audiobook", "borrowed an audiobook",
          "borrowed an audiobook"), 60, 700),
    RCtx("farms", "A farm cooperative has {first} and {second}.",
         "Some farmers grow both crops.", "farmer",
         ("farmers who grow corn", "grows corn", "grow corn"),
         ("farmers who grow soybeans", "grows soybeans", "grow soybeans"), 40, 240),
    RCtx("volunteers", "A community center has {first} and {second}.",
         "Some volunteers do both.", "volunteer",
         ("volunteers who tutor students", "tutors students", "tutor students"),
         ("volunteers who coach a sports team", "coaches a sports team",
          "coach a sports team"), 40, 200),
    RCtx("airport", "One morning, a survey at an airport counted {first} and {second}.",
         "Some travelers did both.", "traveler",
         ("travelers who checked a bag", "checked a bag", "checked a bag"),
         ("travelers who bought food", "bought food", "bought food"), 60, 900),
]}

STATED = [Q(k, 20) for k in range(2, 17)]          # 0.10, 0.15, ..., 0.80


def _dp(v: Q) -> str:
    """0.35, 0.4: a probability as a stem prints it."""
    for k in range(0, 5):
        if (v * 10 ** k).denominator == 1:
            return f"{float(v):.{k}f}" if k else str(v.numerator)
    raise ItemError("this probability does not print as a short decimal")


def reverse_conditional(rng: random.Random, seed: int, *, scenario=None, swap=None,
                        n_given=None, n_asked=None, p=None, stated=None, ask=None,
                        order=None, fmt=None, wrongs=None, tier="hard"):
    """Two group sizes and P(second group | first group) are stated;
    P(first group | second group) is asked."""
    c = REV[scenario] if scenario else REV[rng.choice(sorted(REV))]
    swap = rng.random() < 0.5 if swap is None else swap
    A, B = (c.b, c.a) if swap else (c.a, c.b)          # A is conditioned on first
    p = Q(p) if p is not None else rng.choice(STATED)
    if n_given is None:
        n_given = 20 * rng.randint(max(2, c.lo // 20), c.hi // 20)
    k = p * n_given
    if k.denominator != 1 or not 0 < k < n_given:
        raise ItemError("the stated probability does not give a whole overlap")
    k = int(k)
    if n_asked is None:
        cands = [(a, d) for d in range(2, 13) for a in range(1, d)
                 if Q(a, d).denominator == d and (k * d) % a == 0
                 and k * d // a != n_given and c.lo // 2 <= k * d // a <= c.hi]
        if not cands:
            raise ItemError("no second group size gives a clean answer")
        # half the draws ask about the larger group and half the smaller, so the
        # reversed answer lands above the key as often as below it
        big = [ad for ad in cands if k * ad[1] // ad[0] > n_given]
        small = [ad for ad in cands if k * ad[1] // ad[0] < n_given]
        side = big if (rng.random() < 0.5 and big) or not small else small
        a, d = rng.choice(side)
        n_asked = k * d // a
    if not k < n_asked or n_asked == n_given:
        raise ItemError("the overlap must be smaller than the second group, and the "
                        "two groups must differ in size")
    key_v = Q(k, n_asked)
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    if fmt == "spr" and not _gridok(key_v):
        raise ItemError("this probability is not enterable in five characters")

    order = rng.random() < 0.5 if order is None else order
    first, second = f"{n_given:,} {A[0]}", f"{n_asked:,} {B[0]}"
    intro = c.intro.format(first=second if order else first,
                           second=first if order else second)
    stated = stated or rng.choice(("prob", "percent", "chosen"))
    if stated == "prob":
        said = (f"If one of the {A[0]} is selected at random, the probability that "
                f"the {c.unit} also {B[1]} is {_dp(p)}.")
    elif stated == "percent":
        said = f"Of the {A[0]}, {_dp(p * 100)}% also {B[2]}."
    elif stated == "chosen":
        said = (f"The probability that one of the {A[0]}, chosen at random, also "
                f"{B[1]} is {_dp(p)}.")
    else:
        raise ItemError(f"no stated frame {stated!r}")
    ask = ask or rng.choice(("if_one", "will_be") + (("fraction",) if fmt == "mcq"
                                                     else ()))
    if ask == "if_one":
        q = (f"If one of the {B[0]} is selected at random, what is the probability "
             f"that the {c.unit} also {A[1]}?")
    elif ask == "will_be":
        q = (f"One of the {B[0]} will be chosen at random. What is the probability "
             f"that this {c.unit} also {A[1]}?")
    elif ask == "fraction":
        q = f"What fraction of the {B[0]} also {A[2]}?"
    else:
        raise ItemError(f"no question frame {ask!r}")
    stem = f"{intro} {c.both} {said} {q}"

    flip = p * n_asked / n_given
    pool = {
        "same": (f"assumed the probability is the same in both directions and gave "
                 f"back the stated "
                 f"{_dp(p * 100) + '%' if stated == 'percent' else _dp(p)}", p),
        "flip": (f"scaled {_dp(p)} by {n_asked:,}/{n_given:,} instead of "
                 f"{n_given:,}/{n_asked:,}", flip),
        "over_both": (f"divided the {k:,} {c.unit}s in both groups by {n_given:,} + "
                      f"{n_asked:,}, the two group sizes added together",
                      Q(k, n_given + n_asked)),
        "over_union": (f"divided the {k:,} in both groups by the "
                       f"{n_given + n_asked - k:,} in either group",
                       Q(k, n_given + n_asked - k)),
        "complement": (f"found the share of the {B[0]} who are not in both groups",
                       1 - key_v),
        "stated_complement": (f"subtracted the stated probability from 1, finding "
                              f"the share of the {A[0]} who are not in both groups",
                              1 - p),
        "over_rest": (f"divided the {k:,} in both groups by the {n_asked - k:,} "
                      f"{B[0]} who are not in both groups, instead of by all "
                      f"{n_asked:,}", Q(k, n_asked - k)),
    }
    for name, (why, v) in list(pool.items()):
        if not 0 < v < 1 or v == key_v:
            pool[name] = (why, None)
    if wrongs:
        order_w = wrongs
    else:
        # the reversed conditional comes first on its side of the key, so it
        # prints whenever that side has room; the rest are drawn in turn
        rest = ["flip", "complement", "stated_complement", "over_rest", "over_union",
                "over_both"]
        rng.shuffle(rest)
        order_w = ["same"] + rest
    mistakes = [(why, reduced(v)) for why, v in pick(pool, order_w, wrongs)]
    P = {"kind": "prob_reverse_conditional", "n_given": n_given, "n_asked": n_asked,
         "p": [p.numerator, p.denominator]}
    shown = reduced(key_v).plain() if fmt == "mcq" else grid(key_v)
    rationale = (f"{_dp(p)} of the {n_given:,} {A[0]} is {k:,}, so {k:,} {c.unit}s are "
                 f"in both groups. Of the {n_asked:,} {B[0]}, {k:,} also {A[2]}, so "
                 f"the {'fraction' if ask == 'fraction' else 'probability'} is "
                 f"{k:,}/{n_asked:,} = {shown}.")
    name = "prob.reverse_conditional"
    chosen = mistakes if wrongs else _balanced(rng, reduced(key_v), mistakes)
    if fmt == "spr":
        return spr(name, "counting", tier, seed, stem + GRID_NOTE, key_v, rationale,
                   params=P, mistakes=mistakes)
    mistakes = chosen
    return mcq(name, "counting", tier, seed, stem, reduced(key_v), mistakes, rng,
               rationale, params=P)


# ============================================ prob.count_from_prob_hard1 (3.4)

class GrowCtx:
    """A population counted at two dates, and a share of the later one.

    `text` takes {b} and {n} (the two totals, earlier first), {u} (million or
    thousand), {dir} (increased or decreased), {p} and {var}. `lo`/`hi` bound
    the totals and `plo`/`phi` the probability, in hundredths. `pop` names the
    whole population, for the distractor reasons.
    """

    def __init__(self, key, text, units, lo, hi, plo, phi, var, pop):
        self.key, self.text, self.units = key, text, units
        self.lo, self.hi, self.plo, self.phi = lo, hi, plo, phi
        self.var, self.pop = var, pop


GROW = {c.key: c for c in [
    GrowCtx("voters",
            "In January 2020, there were {b} {u} registered voters in a certain state. "
            "By November 2020, the number of registered voters in the state had {dir} "
            "to {n} {u}. If a registered voter in the state in November 2020 is "
            "selected at random, the probability that the voter lives in the state's "
            "largest county is {p}. In November 2020, the largest county had {var} "
            "{u} registered voters.",
            ("million",), 4, 28, 12, 50, "v", "registered voters"),
    GrowCtx("streaming",
            "A streaming service had {b} {u} subscribers at the end of 2021 and {n} "
            "{u} subscribers at the end of 2022. For a subscriber at the end of 2022 "
            "chosen at random, the probability that the subscriber pays for the "
            "premium plan is {p}. At the end of 2022, {var} {u} subscribers paid for "
            "the premium plan.",
            ("million",), 20, 240, 15, 70, "s", "subscribers"),
    GrowCtx("park",
            "A national park recorded {b} {u} visitors in 2021. In 2022, the number of "
            "visitors {dir} to {n} {u}. If one of the 2022 visitors is selected at "
            "random, the probability that the visitor stayed overnight in the park is "
            "{p}. In 2022, {var} {u} visitors stayed overnight in the park.",
            ("thousand",), 150, 950, 10, 40, "k", "visitors"),
    GrowCtx("university",
            "At the start of 2022, a state university system enrolled {b} {u} "
            "students. A year later, its enrollment had {dir} to {n} {u} students. For "
            "a student enrolled a year later who is chosen at random, the probability "
            "that the student takes at least one online course is {p}. At that time, "
            "{var} {u} students took at least one online course.",
            ("thousand",), 30, 480, 20, 70, "w", "students"),
    GrowCtx("cardholders",
            "On January 1, a city's library system had {b} {u} cardholders. By "
            "December 31 of that year, the number of cardholders had {dir} to {n} "
            "{u}. If a cardholder on December 31 is selected at random, the "
            "probability that the cardholder borrowed an e-book during the year is "
            "{p}. By December 31, {var} {u} cardholders had borrowed an e-book during "
            "the year.",
            ("thousand",), 40, 900, 15, 65, "c", "cardholders"),
    GrowCtx("vehicles",
            "A county had {b} {u} registered vehicles in 2019. By 2023, the number of "
            "registered vehicles in the county had {dir} to {n} {u}. If a vehicle "
            "registered in the county in 2023 is selected at random, the probability "
            "that it is an electric vehicle is {p}. In 2023, {var} {u} of the county's "
            "registered vehicles were electric.",
            ("thousand",), 100, 900, 3, 20, "e", "registered vehicles"),
    GrowCtx("airport",
            "An airport handled {b} {u} passengers in 2018 and {n} {u} passengers in "
            "2019. If a passenger the airport handled in 2019 is selected at random, "
            "the probability that the passenger took an international flight is {p}. "
            "In 2019, {var} {u} of the airport's passengers took international "
            "flights.",
            ("million",), 10, 95, 15, 65, "f", "passengers"),
]}


def count_from_prob_hard1(rng: random.Random, seed: int, *, scenario=None, before=None,
                          n=None, p=None, ask=None, fmt=None, wrongs=None,
                          tier="hard"):
    """A population at two dates and a probability about the later one; the
    count it picks out, to the nearest whole number. The earlier figure is
    not needed."""
    c = GROW[scenario] if scenario else GROW[rng.choice(sorted(GROW))]
    u = c.units[0]
    if before is None:
        before = rng.randint(c.lo, c.hi)
    if n is None:
        step = max(1, before * rng.randint(4, 20) // 100)
        n = before + step if rng.random() < 0.7 else before - step
    if not c.lo // 2 <= n <= c.hi * 3 // 2 or n == before:
        raise ItemError("the later total is out of range for this scenario")
    if u == "thousand" and max(n, before) >= 1000:
        raise ItemError("a count of a thousand thousand or more would print in millions")
    p = Q(p) if p is not None else Q(rng.randint(c.plo, c.phi), 100)
    exact = p * n
    if exact.denominator == 1:
        raise ItemError("the count comes out whole, so there is nothing to round")
    key = int(unambiguous(exact, 1))
    if key < 1:
        raise ItemError("the count rounds to zero")
    fmt = fmt or ("spr" if rng.random() < 0.25 else "mcq")
    ask = ask or ("nearest" if fmt == "spr" else rng.choice(("nearest", "closest")))
    if ask == "closest" and fmt == "spr":
        raise ItemError("a grid-in cannot ask which option is closest")
    direction = "increased" if n > before else "decreased"
    text = c.text.format(b=f"{before:,}", n=f"{n:,}", u=u, dir=direction, p=_dp(p),
                         var=c.var)
    q = (f"To the nearest whole number, what is the value of {c.var} ?"
         if ask == "nearest" else
         f"Which of the following is closest to the value of {c.var} ?")
    stem = f"{text} {q}"

    change = abs(n - before)
    digits = int(p * 100)
    pool = {
        "earlier": (f"applied {_dp(p)} to the {before:,} {u} {c.pop} at the earlier "
                    f"date instead of the {n:,} {u} at the later date",
                    int(snap(p * before, 1))),
        "change": (f"applied {_dp(p)} to the change of {change:,} {u} instead of to "
                   f"the {n:,} {u} {c.pop}", int(snap(p * change, 1))),
        "prob_as_count": (f"read the probability {_dp(p)} as a count of {digits} {u}",
                          digits),
        "complement": (f"used 1 − {_dp(p)} = {_dp(1 - p)} instead of {_dp(p)}, "
                       f"counting the {c.pop} the probability does not describe",
                       n - key),
        "divide": (f"divided {n:,} by {_dp(p)} instead of multiplying",
                   int(snap(n / p, 1))),
        "total": (f"gave the total of {n:,} {u} {c.pop} rather than the part the "
                  f"probability picks out", n),
    }
    for name, (why, v) in list(pool.items()):
        if v is not None and (v < 1 or v == key):
            pool[name] = (why, None)
    if wrongs:
        order = wrongs
    else:
        head = ["earlier", "complement", "prob_as_count", "change"]
        rng.shuffle(head)
        order = head + ["divide", "total"]
    mistakes = [(why, COUNT(v)) for why, v in pick(pool, order, wrongs)]
    P = {"kind": "prob_count_hard1", "before": before, "n": n,
         "p": [p.numerator, p.denominator]}
    rationale = (f"The probability is about the later date, so only the {n:,} {u} "
                 f"matters: {_dp(p)} × {n:,} = {float(exact):g}, which is {key:,} to "
                 f"the nearest whole number. The {before:,} {u} at the earlier date is "
                 f"not needed.")
    name = "prob.count_from_prob_hard1"
    chosen = mistakes if wrongs else _balanced(rng, COUNT(key), mistakes)
    if fmt == "spr":
        return spr(name, "counting", tier, seed, stem, key, rationale, params=P,
                   mistakes=mistakes)
    mistakes = chosen
    item = mcq(name, "counting", tier, seed, stem, COUNT(key), mistakes, rng, rationale,
               params=P)
    if ask == "closest":
        _closest_ok(exact, item)
    return item


# ============================================== prob.two_way.missing_event_cell (3.2)

NICE = [(1, 3), (1, 4), (1, 5), (1, 6), (2, 3), (2, 5), (2, 7), (2, 9), (3, 4), (3, 5),
        (3, 7), (3, 8), (3, 10), (4, 5), (4, 7), (4, 9), (5, 6), (5, 8), (5, 9),
        (5, 12), (7, 10), (7, 12)]


def missing_event_cell(rng: random.Random, seed: int, *, scenario=None, cells=None,
                       cd_axis=None, cd_idx=None, ev_idx=None, p=None, stated=None,
                       fmt=None, wrongs=None, tier="hard"):
    """The cell printed as x is inside the event, so the stated probability is
    x over a total that also contains x: x / (x + r) = p."""
    c = _pick_ctx(rng, scenario)
    given_cells = cells is not None
    if cells is None:
        cells = [[rng.randint(c.lo, c.hi) for _ in c.cols] for _ in c.rows]
    cells = [list(r) for r in cells]
    cd_axis = cd_axis or rng.choice(("row", "col"))
    cd, ev, G, E, cd_idx, ev_idx = _sides(c, Table(cells), cd_axis, cd_idx, ev_idx, rng)
    in_group = [(i, j) for i in range(len(cells)) for j in range(len(cells[0]))
                if (G.rows is None or i in G.rows) and (G.cols is None or j in G.cols)]
    hit = [(i, j) for (i, j) in in_group
           if (E.rows is None or i in E.rows) and (E.cols is None or j in E.cols)]
    if len(hit) != 1:
        raise ItemError("the event and the condition must meet in one cell")
    xr, xc = hit[0]
    rest_cells = [ij for ij in in_group if ij != (xr, xc)]
    if not given_cells:
        a, b = (Q(p).numerator, Q(p).denominator) if p is not None else rng.choice(NICE)
        k = len(rest_cells)
        m_lo = -(-(k * c.lo) // (b - a))
        m_hi = min(k * c.hi // (b - a), c.hi * 3 // (2 * a))
        if m_lo > m_hi:
            raise ItemError("no multiple of this probability fits the scenario's counts")
        # a multiple of b lets "took p of the printed count" land on a whole
        # number too, so that named mistake can print
        both = [v for v in range(m_lo, m_hi + 1) if v % (a * b) == 0]
        whole = [v for v in range(m_lo, m_hi + 1) if v % b == 0]
        roll = rng.random()
        m = (rng.choice(both) if both and roll < 0.5 else
             rng.choice(whole) if whole and roll < 0.75 else rng.randint(m_lo, m_hi))
        r_total = (b - a) * m
        if k == 1:
            parts = [r_total]
        else:
            cut = rng.randint(max(1, r_total // 4), r_total - max(1, r_total // 4))
            parts = [cut, r_total - cut]
        for (i, j), v in zip(rest_cells, parts):
            cells[i][j] = v
        cells[xr][xc] = a * m
    T = Table(cells)
    x = T.cells[xr][xc]
    r_total = sum(T.cells[i][j] for i, j in rest_cells)
    pv = Q(x, x + r_total)
    if not 0 < pv < 1 or x < 1:
        raise ItemError("x must be a positive count and the probability between 0 and 1")
    a, b = pv.numerator, pv.denominator
    if b > 24 or a > 12:
        raise ItemError("the stated probability is not one a stem would print")

    can_pct = (pv * 100).denominator == 1
    can_dec = (pv * 100).denominator == 1 and b != 1
    stated = stated or rng.choice(["frac", "frac", "given"] + (["percent"] if can_pct
                                                               else [])
                                  + (["decimal"] if can_dec else []))
    the = f"the {c.unit}"
    shown = {"decimal": _dp(pv)}.get(stated, f"{a}/{b}")
    if stated in ("frac", "decimal"):
        said = (f"If one of the {cd.g} is chosen at random, the probability that "
                f"{the} {ev.p} is {shown}.")
    elif stated == "percent":
        said = f"Of the {cd.g}, exactly {_dp(pv * 100)}% {ev.plural()}."
    elif stated == "given":
        said = (f"For one of these {c.units} selected at random, the probability of "
                f"selecting {ev.n}, given that {the} {cd.p}, is {shown}.")
    else:
        raise ItemError(f"no stated frame {stated!r}")
    stem = f"{PLAIN[c.key]} {said} What is the value of x ?"

    fmt = fmt or rng.choice(("spr", "mcq"))
    ax = f"{a}x" if a > 1 else "x"
    pool = {
        "group_total": (f"found the total for the {cd.g}, x included, instead of x",
                        x + r_total),
        "times_rest": (f"took {shown} of the printed {r_total:,} as if they were the "
                       f"whole group", Q(a * r_total, b)),
        "inverted": (f"wrote the stated probability as the printed {r_total:,} over the "
                     f"group total instead of x over the group total",
                     Q(r_total * (b - a), a)),
        "numerator": (f"used the numerator of the stated probability, {a}, as x",
                      a if "/" in shown and stated != "percent" else None),
        "no_divide": (f"reached {b - a}x = {a * r_total:,} and stopped without "
                      f"dividing by {b - a}", a * r_total if b - a > 1 else None),
        "denominator": (f"used the denominator of the stated probability, {b}, as x",
                        b if "/" in shown and stated != "percent" else None),
        "wrong_side": (f"moved {ax} to the wrong side of {b}x = {ax} + "
                       f"{a * r_total:,}, solving {b + a}x = {a * r_total:,}",
                       Q(a * r_total, a + b)),
        "rest": (f"gave the printed count {r_total:,} beside x in the same group",
                 r_total if len(rest_cells) == 1 else None),
        "rest_over_p": (f"treated the printed {r_total:,} as {shown} of the group and "
                        f"divided it by {shown}", Q(r_total * b, a)),
    }
    for name, (why, v) in list(pool.items()):
        if v is not None and (Q(v).denominator != 1 or v < 1 or v == x):
            pool[name] = (why, None)
    if wrongs:
        order = wrongs
    else:
        head = ["group_total", "times_rest", "inverted", "wrong_side", "numerator",
                "denominator", "rest_over_p", "no_divide"]
        rng.shuffle(head)
        order = head + ["rest"]
    mistakes = [(why, COUNT(int(v))) for why, v in pick(pool, order, wrongs)]
    P = {"kind": "prob_missing_event_cell", "cells": [list(r) for r in T.cells],
         "hidden": [xr, xc],
         "gv_rows": None if G.rows is None else list(G.rows),
         "gv_cols": None if G.cols is None else list(G.cols),
         "ev_rows": None if E.rows is None else list(E.rows),
         "ev_cols": None if E.cols is None else list(E.cols),
         "p": [a, b]}
    rationale = (f"The {cd.g} number x + {r_total:,}, and x of them {ev.plural()}, so "
                 f"x/(x + {r_total:,}) = {a}/{b}. Then {b}x = {ax} + "
                 f"{a * r_total:,}, "
                 + (f"so x = {x:,}." if b - a == 1 else
                    f"so {b - a}x = {a * r_total:,} and x = {x:,}."))
    table = T.printed(c, margins=False, hide=(xr, xc), mark="x")
    name = "prob.two_way.missing_event_cell"
    chosen = mistakes if wrongs else _balanced(rng, COUNT(x), mistakes)
    if fmt == "spr":
        if not _gridok(x):
            raise ItemError("this count is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem, x, rationale, params=P,
                   table=table, mistakes=mistakes)
    mistakes = chosen
    return mcq(name, "two-way table", tier, seed, stem, COUNT(x), mistakes, rng,
               rationale, params=P, table=table)
