"""Corrected siblings for the trap review (meeting 2026-12-07, task 5).

Each template here replaces one parent in serving (`satbank/serving.py`, REPLACED). The parent still generates by
(template, seed), so saved questions regenerate exactly; nothing here edits it.

  lin.tiered_from_total_alt3  replaces lin.tiered_from_total (families/printed.py)

A review found that the parent's three wrong models (the fee as the constant, the average rate alone, the average
rate plus the fee) all carry the first total F or 0 as their constant, so the key was the one option whose constant
was neither: 400 of 400 draws. The sibling calls its parent with the same rng, so the stem, the numbers, the tier
and the format are the parent's, then offers the options again the way the scenario variant
lin.tiered_from_total_alt2 (families/scenario_w3.py) does:
  * always the slip "found the fixed part correctly but charged every hour at the average rate" (avg x + b), which
    shares the key's constant;
  * two more from pairs that each hold one route at the key's own rate and at most one route using F, so neither
    the constant nor the rate singles the key out.
option_check.check_tiered_from_total_alt3 enforces both on the printed options.

A draw that prints an official stem word for word is thrown back: practice never serves one (server/drill.py
pinned()), so the sibling would spend that seed on nothing.
"""

from __future__ import annotations

import dataclasses
import functools
import random
import re
from fractions import Fraction as Q

from ....item import Item, ItemError, Mis
from ...linear_functions.common import lin_text, numtext
from .define import _text_item, pair, sig
from .printed import tiered_from_total

__all__ = ["tiered_from_total_alt3"]

# each pair holds a route at the key's rate (fee_const or no_const) and at most one route using the first total F;
# ("fee_const", "average_fee") would leave the key alone at its rate with average_const, so it is not offered
PAIRS = [("fee_const", "average"), ("fee_const", "no_const"), ("average_fee", "no_const"), ("average", "no_const")]


def _flat(stem: str) -> str:
    return re.sub(r"\s+", " ", str(stem).lower()).strip()


@functools.lru_cache(maxsize=1)
def _official_stems() -> frozenset:
    """The stems this topic's official reproductions print, flattened the way server/drill.py pinned() does."""
    from ..sources import ALL
    out = set()
    for src in ALL:
        try:
            out.add(_flat(src.build(random.Random(0)).stem))
        except Exception:                                           # noqa: BLE001
            continue
    return frozenset(out)


def tiered_from_total_alt3(rng: random.Random, seed: int, *, wrongs=None, **kw) -> Item:
    """The parent's fee for the first k hours and one total, with wrong models that share the key's constant and
    rate."""
    it = tiered_from_total(rng, seed, **kw)
    if _flat(it.stem) in _official_stems():
        raise ItemError("the draw reproduces an official stem")
    p = it.params
    F, T, k, n = Q(*p["F"]), Q(*p["T"]), int(p["k"]), int(p["n"])
    r = (T - F) / (n - k)
    b = F - r * k
    avg = T / n

    def L(mm, bb):
        return pair(f"f(x) = {lin_text(mm, bb)}", mm, bb)
    per = f"${numtext(T)} ÷ {n}"
    pool = {"fee_const": Mis("used the fee for the first hours as the constant term", L(r, F)),
            "average": Mis(f"charged every hour at the average rate, {per}", L(avg, 0)),
            "average_fee": Mis(f"used the average rate, {per}, and added the fee for the first hours",
                               L(avg, F)),
            "no_const": Mis("left out the fixed part of the cost", L(r, 0)),
            "average_const": Mis(f"found the fixed part correctly but charged every hour at the average rate, "
                                 f"{per}", L(avg, b))}
    order = list(wrongs) if wrongs else ["average_const", *rng.choice(PAIRS)]
    name = "lin.tiered_from_total_alt3"
    P = {k_: v for k_, v in p.items() if k_ not in ("texts", "sigs")}
    P["kind"] = "lf_tiered_from_total_alt3"
    out = _text_item(name, it.skill, it.difficulty, seed, it.stem, f"f(x) = {lin_text(r, b)}", sig(r, b),
                     [pool[w] for w in order], rng, P, it.rationale)
    return dataclasses.replace(out, table=it.table, figure=it.figure)
