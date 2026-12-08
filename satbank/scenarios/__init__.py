"""The scenario library: real-world cases that word-problem templates draw from, one case per seed.

Design: spec/meeting-2026-12-07/notes/scenarios-design.md. Briefs: spec/meeting-2026-12-07/scenarios/.

A case is vocabulary and believable number ranges, never an answer. It names who or what the problem is about
(`actor`, `scene`), gives each role its structure needs a unit and a range (`roles`), and gives the sentences a
template assembles a stem from (`text`). The template keeps the mathematics, the question sentence, the named wrong
answers and the audit; the case only decides what the problem is about and which numbers are believable for it.

Where cases live:
  structures/<structure>.py      the structure's CONTRACT (roles, text slots, derived values) and 3 worked cases
  cases/<structure>_<writer>.py  a writer's cases for one structure (CASES = [...], optional NEW_KINDS = {...})

Stability. `pool(structure, upto)` returns the cases of every wave up to `upto` in a fixed order (wave, then id).
A template pins the wave it reads (`pick(rng, "two_item", upto="s1")`), so cases added in a later wave never move
an existing template's draws. Once a wave ships, `frozen.json` holds a digest of each of its cases and check.py
fails on any change: a shipped case is never edited, only retired from later waves by a new case.

Serving. `satbank/serving.py` VARIANTS maps a parent template to its scenario siblings and the share of the
parent's draws each one takes; server/practice.py leaves the siblings out of the pools and draws them in place of
the parent (deterministic per learner and draw).
"""

from __future__ import annotations

import importlib
import pkgutil
import random
import re
from dataclasses import dataclass, field
from fractions import Fraction as F
from typing import Callable

from . import units as U

__all__ = ["Qty", "Var", "Case", "Contract", "WAVES", "DOMAINS", "STRUCTURES", "pool", "pick", "draw",
           "fill", "printed", "all_cases", "new_kinds"]

WAVES = ("s1",)                 # append a wave when the previous one ships
DOMAINS = ("agriculture", "commerce", "food", "travel", "transport", "sport", "health", "school", "home",
           "build", "nature", "science", "civic", "money", "work", "art", "leisure", "tech", "shipping")


def _f(v) -> F:
    return F(str(v)) if isinstance(v, (str, float)) else F(v)


@dataclass(frozen=True)
class Qty:
    """A number the stem prints. `unit` from units.py; `per` (a unit too) for a rate, the denominator the text
    must name ("per hour", "for each hour"); `kind` from plausible.py or the file's NEW_KINDS."""
    label: str
    unit: str
    lo: F | int | str
    hi: F | int | str
    step: F | int | str = 1
    kind: str = ""
    per: str | None = None
    whole: bool = False

    def grid(self) -> list[F]:
        lo, hi, step = _f(self.lo), _f(self.hi), _f(self.step)
        n = (hi - lo) / step
        return [lo + k * step for k in range(int(n) + 1)]


@dataclass(frozen=True)
class Var:
    """A variable the stem names with a letter (x, h, C). A range when the template draws a value for it (how many
    tickets, how many hours); none when it is only an unknown (a total the equation gives)."""
    label: str
    unit: str = "count"
    letter: str = ""
    lo: F | int | str | None = None
    hi: F | int | str | None = None
    step: F | int | str = 1
    whole: bool = False
    kind: str = ""

    def grid(self) -> list[F]:
        if self.lo is None:
            return []
        return Qty(self.label, self.unit, self.lo, self.hi, self.step).grid()


@dataclass(frozen=True)
class Case:
    id: str                         # <prefix>.<scene>.<thing>, unique, never reused or renamed
    since: str                      # the wave it belongs to (WAVES)
    structure: str
    domain: str                     # DOMAINS
    actor: str                      # "a farmer", "a movie theater"
    scene: str                      # "sells small and large bags of popcorn"
    roles: dict                     # role name -> Qty | Var, per the structure's CONTRACT
    text: dict                      # slot name -> sentence or phrase, {role} placeholders only
    model: tuple = ()               # official SAT items whose shape this follows: "<slug>/<id>" or "bluebook/<id>"
    note: str = ""                  # the real-world basis of the ranges
    sign: int = 1                   # +1 grows or adds, -1 falls or takes away (where the structure asks)
    limits: dict = field(default_factory=dict)   # derived value name -> (lo, hi)
    extra: dict = field(default_factory=dict)    # structure-specific fields the CONTRACT documents


@dataclass(frozen=True)
class Contract:
    """What every case of a structure must give. `derive(case, values)` returns the derived values check.py
    bounds at every range corner (the structure's own formula), e.g. the total cost or the end amount."""
    name: str
    prefix: str                     # id prefix, e.g. "ti" for two_item
    roles: tuple                    # required role names
    text: tuple                     # required text slots
    optional_text: tuple = ()
    derive: Callable | None = None
    doc: str = ""


STRUCTURES: dict[str, Contract] = {}
_CASES: dict[str, list[Case]] = {}
_NEW_KINDS: dict[str, tuple] = {}
KIND_CLASH: list[str] = []             # one NEW_KINDS name defined with different bounds in two files (check.py fails)
ORIGIN: dict[str, list[str]] = {}       # case id -> the module(s) that define it ("structures.two_item", "cases.two_item_w4")


def _load() -> None:
    if STRUCTURES:
        return
    from . import cases as cases_pkg
    from . import structures as st_pkg
    found: dict[str, list[Case]] = {}
    for mod in sorted(pkgutil.iter_modules(st_pkg.__path__), key=lambda m: m.name):
        m = importlib.import_module(f"{st_pkg.__name__}.{mod.name}")
        STRUCTURES[m.CONTRACT.name] = m.CONTRACT
        found.setdefault(m.CONTRACT.name, []).extend(getattr(m, "CASES", []))
        for c in getattr(m, "CASES", []):
            ORIGIN.setdefault(c.id, []).append(f"structures.{mod.name}")
    for mod in sorted(pkgutil.iter_modules(cases_pkg.__path__), key=lambda m: m.name):
        m = importlib.import_module(f"{cases_pkg.__name__}.{mod.name}")
        for c in getattr(m, "CASES", []):
            found.setdefault(c.structure, []).append(c)
            ORIGIN.setdefault(c.id, []).append(f"cases.{mod.name}")
        for k, v in getattr(m, "NEW_KINDS", {}).items():
            if k in _NEW_KINDS and tuple(_NEW_KINDS[k][:3]) != tuple(v[:3]):
                KIND_CLASH.append(f"{k}: {_NEW_KINDS[k][-1]} says {_NEW_KINDS[k][:3]}, {mod.name} says {v[:3]}")
            _NEW_KINDS[k] = v + (mod.name,)
    rank = {w: i for i, w in enumerate(WAVES)}
    for s, cs in found.items():
        _CASES[s] = sorted(cs, key=lambda c: (rank.get(c.since, len(WAVES)), c.id))


def all_cases() -> dict[str, list[Case]]:
    _load()
    return _CASES


def new_kinds() -> dict[str, tuple]:
    _load()
    return _NEW_KINDS


def pool(structure: str, upto: str) -> list[Case]:
    """The cases of `structure` in waves up to `upto`, in their fixed order."""
    _load()
    if structure not in STRUCTURES:
        raise KeyError(f"no structure {structure!r}")
    keep = set(WAVES[:WAVES.index(upto) + 1])
    return [c for c in _CASES.get(structure, []) if c.since in keep]


def pick(rng: random.Random, structure: str, upto: str, where: Callable[[Case], bool] | None = None) -> Case:
    """One case for this draw. `where` narrows the pool (a template that needs a money total, say); the
    narrowing must not depend on the rng, so the pool stays fixed for a seed."""
    cases = [c for c in pool(structure, upto) if where is None or where(c)]
    if not cases:
        raise LookupError(f"no {structure} case in waves up to {upto} passes the filter")
    return cases[rng.randrange(len(cases))]


def draw(rng: random.Random, case: Case, name: str) -> F:
    """A value of one role from its range, on its step."""
    grid = case.roles[name].grid()
    if not grid:
        raise ValueError(f"{case.id}: role {name} has no range to draw from")
    return grid[rng.randrange(len(grid))]


_SLOT = re.compile(r"\{([a-z_][a-z0-9_]*)\}")


def printed(case: Case, name: str, v) -> str:
    """One role's value as the page prints it: '$3.50', '12 gallons', '15%', '1 foot'."""
    role = case.roles[name]
    return U.qty(v, role.unit)


def fill(case: Case, slot: str, values: dict | None = None, **extra) -> str:
    """A text slot with its {role} placeholders printed through units.qty, and any extra placeholders (the
    template's own: {name}, {eq}) filled verbatim. A placeholder with no value is an error, never left in."""
    values = values or {}
    text = case.text[slot]

    def sub(m):
        k = m.group(1)
        if k in extra:
            return str(extra[k])
        if k in values:
            return printed(case, k, values[k])
        raise KeyError(f"{case.id}: slot {slot} needs a value for {{{k}}}")
    return _SLOT.sub(sub, text)


def placeholders(text: str) -> set[str]:
    return set(_SLOT.findall(text))
