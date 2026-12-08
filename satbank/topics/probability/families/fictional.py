"""Task 3 (meeting 2026-12-07): served two-way templates that never print false real-world data.

The `taxes` scenario of `world.TWO_WAY` is a table of the real US states (official 3.1 prints the real counts).
A free draw makes its cells up at random, so it printed tables such as 73 states, with made-up tax counts. The
parents below keep generating by (template, seed) for saved questions, so they are not edited; each sibling here
replaces its parent in serving (`satbank/serving.py` REPLACED) and never draws a real-world table:

  parent                          sibling                          also corrected (task 5 rules, MATH-WRITER kind B)
  prob.two_way.marginal           prob.two_way.marginal_alt2       1/N options (100 times off the key) not offered;
                                                                   key letter placed by the seed
  prob.two_way.conditional        prob.two_way.conditional_alt1    options above 1 not offered; the key was never
                                                                   on A (0 of 784 draws), now placed by the seed
  prob.two_way.missing_cell       prob.two_way.missing_cell_alt1   (grid-in only: the parent's draw, renamed)

The mathematics, stems, tiers, formats and named wrong answers are the parents'; a wrong answer that is not a
probability strictly between 0 and 1 is not offered, and the key's letter comes from the seed through
`traps._place`, as in every corrected sibling of this topic. `prob.two_way.joint` is replaced by `joint_alt1`
(families/traps.py), which refuses the same tables in place.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError
from ..values import griddable, mcq, spr
from ..world import Event, meet
from .derived import missing_cell
from .traps import GRID_NOTE, REAL_WORLD, _as_spr, _fmt, _place
from .twoway import (FRAMES, HEDGED, SURFACES, _ask, _ask_cond, _closest, _label, free,
                     grid_exact, guard_surface, intro_of, params_of, render, sentence, setup)
from .variety import _salt

__all__ = ["marginal_alt2", "conditional_alt1", "missing_cell_alt1"]


def _setup(rng, scenario, cells):
    c, T = setup(rng, scenario, cells)
    if scenario is None and c.key in REAL_WORLD:
        raise ItemError(f"the {c.key} table describes the real world, so a free draw of "
                        f"its cells would print false data")
    return c, T


# ===================================================== prob.two_way.marginal_alt2

def marginal_alt2(rng: random.Random, seed: int, *, scenario=None, cells=None, axis=None,
                  idx=None, surface=None, places=None, frame=None, margins=None,
                  fmt=None, tier="easy"):
    """P(one category), over every unit in the table."""
    name = "prob.two_way.marginal_alt2"
    _salt(rng, 7)
    c, T = _setup(rng, scenario, cells)
    margins, fmt = free(rng, margins, _fmt(name, seed, fmt))
    if c.condition_axis:
        raise ItemError(f"the {c.key} table is not a plain cross-classification of "
                        f"its units, so an unconditional probability off it means nothing")
    axis = axis or rng.choice(("row", "col"))
    sels = c.rows if axis == "row" else c.cols
    idx = rng.randrange(len(sels)) if idx is None else idx
    sel = sels[idx]
    ev = Event(rows=sel.idx) if axis == "row" else Event(cols=sel.idx)
    surface, places = grid_exact(fmt, surface or rng.choice(SURFACES), places)
    num, N = T.count(ev), T.total
    if not 0 < num < N:
        raise ItemError("a probability of 0 or 1 is not what this question asks")
    guard_surface(num, N, surface, places, False)

    def val(a, b):
        return render(a, b, surface, places) if 0 < a < b else None

    pool = [("not", f"found the probability of the complement, the {N - num:,} "
                    f"{c.units} the question does not count", val(N - num, N)),
            ("one", f"treated the answer as one {c.unit} out of the {N:,}", val(1, N))]
    other = "col" if axis == "row" else "row"
    for i, r in enumerate(c.rows):
        if axis == "row" and i == idx:
            continue
        pool.append((f"row{i}", f"used the number of {r.g} instead of the number of "
                                f"{sel.g}", val(T.row_total(i), N)))
        pool.append((f"row{i}/", f"divided the number of {sel.g} by the number of {r.g} "
                                 f"instead of by the {N:,} {c.units}",
                     val(num, T.row_total(i))))
    for j, col in enumerate(c.cols):
        if axis == "col" and j == idx:
            continue
        pool.append((f"col{j}", f"used the number of {col.g} instead of the number of "
                                f"{sel.g}", val(T.col_total(j), N)))
        pool.append((f"col{j}/", f"divided the number of {sel.g} by the number of {col.g} "
                                 f"instead of by the {N:,} {c.units}",
                     val(num, T.col_total(j))))
    for i in range(T.nr):
        for j in range(T.nc):
            v = T.cells[i][j]
            pool.append((f"cell{i}{j}", f"read a single cell of the table, "
                                        f"{c.rows[i].label} and {c.cols[j].label}, instead "
                                        f"of a whole total", val(v, N)))
            pool.append((f"cell{i}{j}/row", f"read the cell for {c.rows[i].label} and "
                                            f"{c.cols[j].label} and divided it by its own row "
                                            f"total instead of by the {N:,} {c.units}",
                         val(v, T.row_total(i))))
            pool.append((f"cell{i}{j}/col", f"read the cell for {c.rows[i].label} and "
                                            f"{c.cols[j].label} and divided it by its own "
                                            f"column total instead of by the {N:,} {c.units}",
                         val(v, T.col_total(j))))
    # the parent's order of preference, then the rest of the pool as built
    prefer = [f"{other}0", f"{other}1", "not", "one", "cell00", "cell01/row", "cell10/col"]
    pool.sort(key=lambda t: prefer.index(t[0]) if t[0] in prefer else len(prefer))

    stem = sentence(c.select.format(n=f"{T.total:,}"),
                    _ask(c, sel, frame or rng.choice(("pred", "noun"))))
    stem = f"{intro_of(c, T)} {stem}"
    key = render(num, N, surface, places)
    P = params_of("prob_marginal_alt2", c, T, ev, Event(), surface, places)
    rationale = (f"{num:,} of the {N:,} {c.units} {sel.plural()}, so the probability "
                 f"is {key.plain()}.")
    table = T.printed(c, margins=margins)
    if fmt == "spr":
        if not griddable(Q(num, N)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, N),
                   rationale, params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale,
               params=P, table=table)


# =================================================== prob.two_way.conditional_alt1

def conditional_alt1(rng: random.Random, seed: int, *, scenario=None, cells=None,
                     ev_axis=None, ev_idx=None, cd_idx=None, surface=None, places=None,
                     frame=None, margins=True, fmt=None, tier="medium", approx=None):
    """P(A|B) where A and B are each one printed category."""
    name = "prob.two_way.conditional_alt1"
    _salt(rng, 7)
    c, T = _setup(rng, scenario, cells)
    margins, fmt = free(rng, margins, _fmt(name, seed, fmt))
    if c.condition_axis:
        ev_axis = "row" if c.condition_axis == "col" else "col"
    ev_axis = ev_axis or rng.choice(("row", "col"))
    if c.condition_axis and ev_axis == c.condition_axis:
        raise ItemError(f"the {c.key} table only answers a question conditioned on "
                        f"its {c.condition_axis} axis")
    ev_list = c.rows if ev_axis == "row" else c.cols
    cd_list = c.cols if ev_axis == "row" else c.rows
    ev = ev_list[rng.randrange(len(ev_list)) if ev_idx is None else ev_idx]
    cd = cd_list[rng.randrange(len(cd_list)) if cd_idx is None else cd_idx]

    E = Event(rows=ev.idx) if ev_axis == "row" else Event(cols=ev.idx)
    G = Event(cols=cd.idx) if ev_axis == "row" else Event(rows=cd.idx)
    num, den = T.count(meet(E, G)), T.count(G)
    N = T.total
    if den == 0 or not 0 < num < den:
        raise ItemError("a conditional probability of 0 or 1 is not what this asks")
    surface, places = grid_exact(fmt, surface or rng.choice(SURFACES), places)
    frame = frame or rng.choice(FRAMES)
    if approx is None:
        approx = (surface == "decimal" and fmt == "mcq" and frame in HEDGED
                  and rng.random() < 0.45)
    if approx and (surface != "decimal" or frame not in HEDGED):
        raise ItemError("only a decimal answer under a frame that can say "
                        "'closest to' is offered as the closest of four")
    guard_surface(num, den, surface, places, approx)

    def val(a, b):
        return render(a, b, surface, places) if 0 < a < b else None

    n_ev_all = T.count(E)
    pool = [
        ("joint", f"divided by all {N:,} {c.units} instead of by the {den:,} {cd.g}",
         val(num, N)),
        ("reverse", f"divided by the number of {ev.g} instead of by the number of "
                    f"{cd.g} (the conditional the other way round)", val(num, n_ev_all)),
        ("event_over_grand", f"used the number of {ev.g} over all {N:,} {c.units}, "
                             f"ignoring the condition", val(n_ev_all, N)),
        ("complement_in", f"found the fraction of the {cd.g} that are not {ev.g}",
         val(den - num, den)),
        ("cond_over_grand", f"found the probability of the condition itself, that "
                            f"{c.subject} {cd.p}", val(den, N)),
        ("count_as_percent", f"reported the count {num:,} itself as the percent",
         val(num, 100) if surface == "percent" else None),
    ]
    for i, other in enumerate(ev_list):
        if other.idx == ev.idx:
            continue
        o = Event(rows=other.idx) if ev_axis == "row" else Event(cols=other.idx)
        k = T.count(meet(o, G))
        word = "row" if ev_axis == "row" else "column"
        pool.append((f"other{i}", f"read the {word} for {other.label} rather than for "
                                  f"{_label(ev, c, ev_axis)}", val(k, den)))
        pool.append((f"over_other{i}", f"divided by the count for {other.label} instead "
                                       f"of by the total for the {cd.g}", val(num, k)))
        pool.append((f"diff{i}", f"subtracted the counts for {_label(ev, c, ev_axis)} and "
                                 f"{other.label} in the given group instead of using one of "
                                 f"them", val(abs(num - k), den)))
    for i, other in enumerate(cd_list):
        if other.idx == cd.idx:
            continue
        o = Event(cols=other.idx) if ev_axis == "row" else Event(rows=other.idx)
        pool.append((f"in{i}", f"answered the question for the {other.label} group instead",
                     val(T.count(meet(E, o)), T.count(o))))

    stem = f"{intro_of(c, T)} {_ask_cond(c, T, ev, cd, frame, approx, surface, places)}"
    key = render(num, den, surface, places)
    P = params_of("prob_conditional_alt1", c, T, E, G, surface, places, approx)
    tail = (f"and {num:,}/{den:,} is closest to {key.plain()}." if approx else
            f"so the {'percent' if surface == 'percent' else 'probability'} is "
            f"{key.plain()}.")
    rationale = f"There are {den:,} {cd.g}, and {num:,} of them {ev.plural()}, {tail}"
    table = T.printed(c, margins=margins)
    if fmt == "spr":
        if not griddable(Q(num, den)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, den),
                   rationale, params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool, mag_ok=("count_as_percent",))
    item = mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale,
               params=P, table=table)
    if approx:
        _closest(Q(num, den), item)
    return item


# ================================================= prob.two_way.missing_cell_alt1

def missing_cell_alt1(rng: random.Random, seed: int, *, scenario=None, **kw):
    """prob.two_way.missing_cell, never on a real-world table (a grid-in: no letters to place)."""
    item = missing_cell(rng, seed, scenario=scenario, **kw)
    if scenario is None and item.params.get("scenario") in REAL_WORLD:
        raise ItemError(f"the {item.params['scenario']} table describes the real world, so "
                        f"a free draw of its cells would print false data")
    item.template = "prob.two_way.missing_cell_alt1"
    item.params = dict(item.params)
    item.params["kind"] = "prob_missing_cell_alt1"
    return item
