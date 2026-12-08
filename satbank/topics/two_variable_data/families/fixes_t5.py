"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each template here replaces one parent in serving (`satbank/serving.py`, REPLACED). The parent still generates by
(template, seed), so saved questions regenerate exactly; nothing here edits it.

  tvdata.graph_statement_alt3  replaces tvdata.graph_statement (families/describe.py)
  tvdata.graph_statement_alt4  replaces tvdata.graph_statement_alt1 (families/alt_describe.py)

A blind solve found that in these speed-versus-time graphs the peak can fall exactly on the first minute of "the
last N minutes" (N is the length of the last two stretches). "Reached its maximum during the last N minutes" is then
arguable, and the item has two defensible answers. It hit 246 of 1,000 draws of graph_statement and 272 of 1,000 of
graph_statement_alt1. Each sibling calls its parent with the same rng, so the numbers, stem, figure, options, names,
tier and format are the parent's, and refuses a draw in which any point at the peak speed is less than one gridline
from the window's start; the registry then tries the parent's next draw. This is the rule the scenario variant
tvdata.graph_statement_alt2 (families/scenario_w3.py) applies, and option_check.check_graph_statement_alt2 enforces
it on the finished SVG. Everything else the parent draws is kept as it is.

A draw that prints an official stem word for word (graph_statement's Theresa on a treadmill for thirty minutes is
official 1.5's stem) is thrown back too: practice never serves one (server/drill.py pinned()), so the sibling would
spend that seed on nothing.

With the edge draws gone the untrue statement is the "maximum" one on about 69% of draws (the edge draws always had
it true), against about 50% in the parents: a learnable tell. So on a drawn graph a seed-only coin accepts an untrue
"maximum" statement with probability MAX_KEY_ACCEPT and otherwise sends the registry on to the parent's next draw,
which brings the share back near half. The same guard is on tvdata.graph_statement_alt2.
"""

from __future__ import annotations

import dataclasses
import functools
import random
import re
from fractions import Fraction as Q

from ....item import Item, ItemError
from .alt_describe import graph_statement_alt1
from .describe import RUN_CTX, graph_statement

__all__ = ["graph_statement_alt3", "graph_statement_alt4", "peak_on_edge"]

# graph_statement_alt1 draws its chart with xstep=5 for every context
ALT1_XSTEP = 5
# 0.72 x 0.69 (the untrue "maximum" share after the edge rule) is near the parents' 50%
MAX_KEY_ACCEPT = 0.72


def peak_on_edge(params: dict, xstep) -> bool:
    """True when a point at the greatest speed is less than one gridline from the start of "the last N minutes".

    The parents word the window as the last two stretches, so it starts at the third point from the end."""
    pts = [(Q(t), Q(v)) for t, v in params["pts"]]
    start = pts[-3][0]
    top = max(v for _, v in pts)
    return any(abs(t - start) < xstep for t, v in pts if v == top)


def _flat(stem: str) -> str:
    return re.sub(r"\s+", " ", str(stem).lower()).strip()


@functools.lru_cache(maxsize=1)
def _official_stems() -> frozenset:
    """The stems this topic's official reproductions print, flattened the way server/drill.py pinned() flattens
    them."""
    from ..sources import ALL
    out = set()
    for src in ALL:
        try:
            out.add(_flat(src.build(random.Random(0)).stem))
        except Exception:                                           # noqa: BLE001
            continue
    return frozenset(out)


def _corrected(it: Item, xstep, name: str, seed: int, drawn: bool) -> Item:
    if peak_on_edge(it.params, xstep):
        raise ItemError("the greatest speed falls on the start of the last stretch")
    if _flat(it.stem) in _official_stems():
        raise ItemError("the draw reproduces an official stem")
    if drawn and "reached its maximum" in it.choices["ABCD".index(it.answer)] \
            and random.Random(f"{seed}:maxbal").random() >= MAX_KEY_ACCEPT:
        raise ItemError("this seed keeps a statement other than the maximum as the untrue one")
    return dataclasses.replace(it, template=name, params=dict(it.params, kind=name))


def graph_statement_alt3(rng: random.Random, seed: int, **kw) -> Item:
    """The parent's speed graph and its one untrue statement, with the peak never on the edge of the last stretch."""
    it = graph_statement(rng, seed, **kw)
    xstep = next(d["xstep"] for d in RUN_CTX if d["name"] == it.params["name"])
    return _corrected(it, xstep, "tvdata.graph_statement_alt3", seed, kw.get("pts") is None)


def graph_statement_alt4(rng: random.Random, seed: int, **kw) -> Item:
    """The parent's speed graph and its one untrue statement, with the peak never on the edge of the last stretch."""
    it = graph_statement_alt1(rng, seed, **kw)
    return _corrected(it, ALT1_XSTEP, "tvdata.graph_statement_alt4", seed, kw.get("pts") is None)
