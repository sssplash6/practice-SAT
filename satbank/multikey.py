"""Grid-ins whose question admits several right answers key every one of them.

On the SAT a student-produced response can have more than one right value ("What is one
possible solution to |x - 3| = 20?": 23 and -17), and College Board's keys list them all
("23, -17"). A template that keyed only the value it happened to build marked the other one
wrong (meeting 2026-12-10, task 2; measured by tools/multi_answer_measure.py).

`keyed_all(fn, asks)` wraps a template's generator. For a grid-in draw whose question asks for
one of several values (its params' `ask` in `asks`; every grid-in draw when `asks` is None),
the key gains every right value, found by the topic's independent solver registered as
`all:<kind>` in its audit module. The value the template keyed stays first, the explanation
names the others, and a named mistake equal to a right value is dropped. Multiple-choice draws
and draws with a one-answer ask come back unchanged, byte for byte. satbank.audit checks a
listed key against the same `all:<kind>` solver.
"""
from __future__ import annotations

import dataclasses
import functools
from fractions import Fraction

from .item import Item, fold_entry


def _exact(text: str) -> Fraction:
    return Fraction(fold_entry(str(text)).replace(" ", "").lstrip("+"))


def grid_form(v: Fraction) -> str:
    """How a value is keyed: a whole number, an exact short decimal, else a fraction."""
    v = Fraction(v)
    if v.denominator == 1:
        return str(v.numerator)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    if d == 1:
        s = f"{float(v):.6f}".rstrip("0").rstrip(".")
        if Fraction(s) == v and len(s.lstrip("-")) <= 5:
            return s
    return f"{v.numerator}/{v.denominator}"


def _said(forms: list[str]) -> str:
    if len(forms) == 2:
        return f"Both {forms[0]} and {forms[1]} are right, so either one is accepted."
    return f"Each of {', '.join(forms[:-1])} and {forms[-1]} is right, so any one of them is accepted."


def key_all(item: Item, values) -> Item:
    """The item with every right value keyed, the template's own value first."""
    try:
        keyed = _exact(item.answer)
    except (ValueError, ZeroDivisionError):
        return item                                       # already a list, or not a number
    vals: list[Fraction] = []
    for v in values:
        v = Fraction(v)
        if v not in vals:
            vals.append(v)
    if keyed not in vals:
        raise ValueError(f"{item.template}: keyed {item.answer!r} is not among the solutions {vals}")
    others = sorted(v for v in vals if v != keyed)
    if not others:
        return item
    forms = [item.answer] + [grid_form(v) for v in others]
    right = set(vals)

    def is_right(m) -> bool:
        try:
            return m.value is not None and Fraction(float(m.value)).limit_denominator(10 ** 6) in right
        except (TypeError, ValueError, OverflowError):
            return False

    return dataclasses.replace(
        item,
        answer=", ".join(forms),
        rationale=f"{item.rationale.rstrip()} {_said(forms)}",
        spr_mistakes=[m for m in item.spr_mistakes if not is_right(m)],
        params=dict(item.params, keyed="all"),
    )


def keyed_all(fn, asks=None):
    """Wrap a template so its several-answer grid-in draws key every right value."""
    @functools.wraps(fn)
    def wrapped(rng, seed, **kw):
        item = fn(rng, seed, **kw)
        if item.fmt != "spr" or (asks is not None and item.params.get("ask") not in asks):
            return item
        from .audit import solvers
        every = solvers().get("all:" + str(item.params.get("kind")))
        if every is None:
            raise RuntimeError(f"{item.template}: no all:{item.params.get('kind')} solver")
        return key_all(item, every(item.params))
    return wrapped
