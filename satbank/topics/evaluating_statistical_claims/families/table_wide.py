"""Corrected siblings of the two table templates (meeting 2026-12-07, task 5).

`esc.generalize_table` and `esc.generalize_table_alt1` print four options that
all sit inside the sampling frame: a group read off the table's column, the
whole sample, the part of the sample the table reports, and the frame itself.
So the key is always the largest set on the page, and the only option with no
number in it: a student who picks "the biggest group" is right without knowing
what random selection earns.

These siblings keep the parents' studies, stems, tables, tiers and rule, and
add the misconception that makes the question a question: **a population
wider than the frame** ("All patients at all clinics in the city"), the
mistake of generalizing past the place the units were drawn from. It is always
printed, beside the whole sample and one of the parents' two other wrong
answers (the table's column, or the part of the sample the table reports), so
the largest group on the page is never the answer and the answer is never the
only option without a number.

* `esc.generalize_table_alt2` replaces `esc.generalize_table` (the parent's
  three studies, `world.TABLES`);
* `esc.generalize_table_alt3` replaces `esc.generalize_table_alt1` (its eight
  studies, `table_alt.TABLES_ALT`).

Each study is copied with one more value on its place dimension, the wider
place, above the sampled one; the parents' catalogues are not touched. The key
is still derived by `scope._build` from the frame the stem is written from.
"""

from __future__ import annotations

import dataclasses
import random

from ....item import ItemError
from ..world import TABLES, Dim, Scope, Val, option_phrase, pops_of
from .scope import _build
from .table_alt import TABLES_ALT

__all__ = ["generalize_table_wide", "generalize_table_wide_alt", "TABLES_WIDE",
           "TABLES_ALT_WIDE"]

# study key -> (how an option names the wider place, where the units came from)
WIDER = {
    "trivia": (" in the state", "one tournament"),
    "clinic": (" at all clinics in the city", "one clinic"),
    "bookshop": (" of all reading clubs in the city", "one reading club"),
    "alt_reefs": (" in the region", "one marine park"),
    "alt_restaurants": (" in the state", "one city"),
    "alt_homework": (" at all high schools in the state", "one high school"),
    "alt_soccer": (" in all youth leagues in the state", "one league"),
    "alt_farms": (" in the state", "one county"),
    "alt_parks": (" in the state", "one city"),
    "alt_music": (" at all music schools in the state", "one music school"),
    "alt_subway": (" of the city’s buses and trains",
                   "the riders with a monthly subway pass"),
}

# a stem never prints the wider place: the units are not drawn from it
NEVER = "\x00not a sampled place\x00"


def _widen(sc: Scope) -> Scope:
    """The same study with the wider place above the sampled one."""
    frag, _ = WIDER[sc.key]
    place = sc.dim("place")
    (top, val), = [(k, v) for k, v in place.values.items() if v.parent is None]
    values = {top: Val("wide", val.frag, val.stem), "wide": Val(None, frag, NEVER)}
    dims = tuple(Dim(d.name, d.slot, values) if d.name == "place" else d
                 for d in sc.dims)
    return dataclasses.replace(sc, key="wide_" + sc.key, dims=dims,
                               extra=dict(sc.extra))


TABLES_WIDE: dict[str, Scope] = {f"wide_{k}": _widen(v) for k, v in TABLES.items()}
TABLES_ALT_WIDE: dict[str, Scope] = {f"wide_{k}": _widen(v)
                                     for k, v in TABLES_ALT.items()}


def _wrongs(sc: Scope, rng: random.Random) -> list[str]:
    """The wider population, the whole sample, and one of the parents' other
    two wrong answers (the table's column, or the part of the sample the table
    reports). The whole sample is always printed: it is the group of measured
    units every reader checks the stem's sample size against."""
    other = next(d.name for d in sc.dims if d.name != "place")
    ids = {(spec[other], spec["place"]): pid for pid, spec in pops_of(sc).items()}
    sampled = next(k for k, v in sc.dim("place").values.items() if v.parent == "wide")
    return [ids["any", "wide"], "sample",
            rng.choice((ids["high", sampled], "subsample"))]


def _name_wider(item, sc: Scope) -> None:
    """The wider option's name says where the units really came from."""
    other = next(d.name for d in sc.dims if d.name != "place")
    text = option_phrase(sc, {other: "any", "place": "wide"})
    _, where = WIDER[sc.key[len("wide_"):]]
    i = item.choices.index(text)
    item.reasons[i] = (f"generalized past the sampling frame, although the "
                       f"{sc.unit} were selected from {where} only")


def generalize_table_wide(rng: random.Random, seed: int, *, ctx=None, tier="hard"):
    """`esc.generalize_table` with a population wider than the frame printed."""
    sc = (TABLES_WIDE[ctx] if ctx is not None
          else TABLES_WIDE[rng.choice(sorted(TABLES_WIDE))])
    e = sc.extra
    cut = rng.randint(*e["cut"])
    cut2 = cut + rng.randint(2, 3)
    lo = rng.randint(*e["band"])
    mid = lo + rng.randint(4, 8)
    hi = mid + 1
    a, b, c, d = (rng.randrange(4, 12), rng.randrange(2, 8), rng.randrange(2, 8),
                  rng.randrange(14, 34, 2))
    m = a + b + c + d
    lo_n, hi_n = sc.nrange
    n = rng.randrange(max(lo_n, m + 5), hi_n + 1, sc.nstep)
    if n <= m:
        raise ItemError("the table reports a part of the sample, so it is smaller")
    if sc.key == "wide_trivia" and (n, cut, m) == (55, 3, 40):
        raise ItemError("this is the stem of official item 3.2")

    extra = dict(cut=cut, cut2=cut2, lo=lo, mid=mid, hi=hi, m=m)
    frame = dict(sc.frame)
    place = sc.dim("place").values[frame["place"]]
    stem = (sc.draw["random"].format(n=n, frm=place.stem, **extra) + " " + sc.ask)
    col1, col2 = (s.format(**extra) for s in e["cols"])
    row1, row2 = (s.format(**extra) for s in e["rows"])
    table = [[e["rowhead"], col1, col2, "Total"],
             [row1, str(a), str(b), str(a + b)],
             [row2, str(c), str(d), str(c + d)],
             ["Total", str(a + c), str(b + d), str(m)]]
    item = _build(sc, rng, seed, "esc.generalize_table_alt2", tier, n, "random",
                  frame, _wrongs(sc, rng), extra, stem, table=table)
    _name_wider(item, sc)
    return item


def generalize_table_wide_alt(rng: random.Random, seed: int, *, ctx=None,
                              tier="hard"):
    """`esc.generalize_table_alt1` with a population wider than the frame printed."""
    sc = (TABLES_ALT_WIDE[ctx] if ctx is not None
          else TABLES_ALT_WIDE[rng.choice(sorted(TABLES_ALT_WIDE))])
    e = sc.extra
    cut = rng.randint(*e["cut"])
    cut2 = cut + rng.randint(*e["step"])
    a0, a1, astep = e["lo"]
    lo = rng.randrange(a0, a1 + 1, astep)
    hi = lo + rng.choice(e["width"])
    mid = hi - 1
    a, b, c, d = (rng.randrange(3, 10), rng.randrange(2, 8), rng.randrange(2, 8),
                  rng.randrange(6, 20))
    m = a + b + c + d
    lo_n, hi_n = sc.nrange
    n = rng.randrange(max(lo_n, (m + 5 + sc.nstep - 1) // sc.nstep * sc.nstep),
                      hi_n + 1, sc.nstep)
    if n <= m:
        raise ItemError("the table reports a part of the sample, so it is smaller")

    extra = dict(cut=cut, cut2=cut2, lo=lo, mid=mid, hi=hi, m=m)
    frame = dict(sc.frame)
    place = sc.dim("place").values[frame["place"]]
    stem = sc.draw["random"].format(n=n, frm=place.stem, **extra) + " " + sc.ask
    col1, col2 = (s.format(**extra) for s in e["cols"])
    row1, row2 = (s.format(**extra) for s in e["rows"])
    table = [[e["rowhead"], col1, col2, "Total"],
             [row1, str(a), str(b), str(a + b)],
             [row2, str(c), str(d), str(c + d)],
             ["Total", str(a + c), str(b + d), str(m)]]
    item = _build(sc, rng, seed, "esc.generalize_table_alt3", tier, n, "random",
                  frame, _wrongs(sc, rng), extra, stem, table=table)
    _name_wider(item, sc)
    return item
