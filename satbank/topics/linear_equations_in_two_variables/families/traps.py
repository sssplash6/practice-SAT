"""Corrected siblings from the trap review (meeting 2026-12-07, task 5).

Each template here replaces a parent in serving (satbank/serving.py REPLACED): the
parent keeps generating by (template, seed) for saved questions, and every new draw
comes from the sibling. Same mathematics, stems, tiers and formats as the parent and
the same named misconceptions; what changes is which of them print, and how, so the
key cannot be found without the mathematics.

  le2.intercepts_alt1         le2.intercepts: on the drawn line, the key was the only
                              point with a negative coordinate in a third of its
                              draws; the point read onto the wrong axis now prints
                              ahead of the reciprocal, so a negative is never alone
  le2.line_from_graph_alt1    le2.line_from_graph: a fractional slope printed as
                              (1/3)x only in the key; the sign-reading mistake now
                              prints with the inverted and swapped ones, so a
                              bracketed slope is never alone
  le2.interpret_excess_alt2   le2.interpret_excess_alt1: the right sentence was the
                              longest by 15% in 34 of 40 draws; the four sentences
                              are rewritten to similar lengths
  le2.coef_gap_mcq_alt2       le2.coef_gap_mcq: the key sat at B in 70% of draws and
                              "took both amounts off the total" printed a number a
                              hundred times the key; the gap is drawn so the key
                              lands at each letter, with named mistakes on both
                              sides, and the total-minus option is gone
  le2.coef_gap_mcq_alt3       le2.coef_gap_mcq_alt1: the same total-minus option
  le2.context_substitute_alt1 le2.context_substitute: wrong answers printed as
                              5,408/479 pounds and 338/25 (a price, as a fraction);
                              options print as decimals, the way the source items
                              print them (9.5, 8.75), a wrong value with no short
                              decimal is not offered, and the pounds frame names two
                              more mistakes so it still has three to print

Nothing here edits a parent or a helper a parent uses.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis
from ..common import (MINUS, choose, coef_text, dec, ex, lin_text, numtext, point_text,
                      q, sig, std_text, text_item)
from . import graphs as G
from . import lines as L
from . import solve as V
from .bb import GAP, _r, _span
from .m2alts import EXCESS_ALT, GAP_ALT, _guarded

__all__ = ["intercepts_alt1", "line_from_graph_alt1", "interpret_excess_alt2",
           "coef_gap_mcq_alt2", "coef_gap_mcq_alt3", "context_substitute_alt1"]


def _relabel(item: Item, template: str, kind: str) -> Item:
    """A parent's draw for an ask the review found sound, under this sibling's name."""
    item.template = template
    item.params = dict(item.params, kind=kind)
    return item


# ================================================== le2.intercepts_alt1

def intercepts_alt1(rng: random.Random, seed: int, *, mode=None, m=None, b=None,
                     A=None, B=None, C=None, name=None, fmt=None) -> Item:
    """Where a line crosses an axis, read off an equation or off a picture."""
    mode = mode or rng.choice(["graph_point", "equation_y", "standard_x", "ratio"])
    if mode != "graph_point":
        return _relabel(L.intercepts(rng, seed, mode=mode, m=m, b=b, A=A, B=B, C=C),
                        "le2.intercepts_alt1", "le2_intercepts_alt1")

    M = q(m) if m is not None else Q(rng.randint(1, 6), rng.choice([1, 2, 4, 5]))
    Bv = q(b) if b is not None else q(rng.choice([rng.randint(2, 12),
                                                  rng.randint(-12, -2)]))
    if M == 0 or Bv == 0:
        raise ItemError("the drawn line must slope and must miss the origin")
    den = M.denominator
    lo, hi = 0, den * rng.randint(2, 4)
    ys = [M * lo + Bv, M * hi + Bv]
    if any(v.denominator != 1 for v in ys):
        raise ItemError("the drawn line must pass through lattice points")
    ylo, yhi = min(int(ys[0]), int(ys[1]), 0), max(int(ys[0]), int(ys[1]), 0)
    if hi - lo > 20 or yhi - ylo > 20:
        raise ItemError("the drawn line would not fit a readable grid")
    fig = coordinate_grid(lo, hi + 1, ylo - 1, yhi + 1,
                          segments=[((lo, int(ys[0])), (hi, int(ys[1])))])
    # the parent's one stem is official 1.21's word for word, so practice skips every
    # draw of it (server/drill.py pinned); the same question, worded the SAT's other ways
    stem = rng.choice(["What is the y-intercept of the line shown in the xy-plane?",
                       "At what point does the line shown cross the y-axis?",
                       "The line shown is graphed in the xy-plane. What is the "
                       "y-intercept of the line?"])
    why = ("The y-intercept is the point where the drawn line crosses the vertical "
           "axis, and the first coordinate of any such point is zero.")
    key = point_text(0, Bv)
    ks = sig("pt", 0, Bv)
    # The parent printed the reciprocal before the point read onto the wrong axis,
    # so a negative y-intercept stood alone among three non-negative points. The
    # wrong-axis point carries the key's sign, and the x-intercept (drawn only when
    # the line reaches the horizontal axis inside the grid at a gridline) the other
    # sign, so each sign is shared whichever way the line runs.
    xi = -Bv / M
    wrong = [Mis("changed the sign of the value read off the axis",
                 (point_text(0, -Bv), sig("pt", 0, -Bv))),
             Mis("wrote the value read off the vertical axis as an x-coordinate",
                 (point_text(Bv, 0), sig("pt", Bv, 0)))]
    if xi.denominator == 1 and 0 < xi <= hi:
        wrong.append(Mis("gave the point where the line meets the horizontal axis, "
                         "which is the x-intercept", (point_text(xi, 0),
                                                      sig("pt", xi, 0))))
    wrong.append(Mis("gave the origin rather than the point where the line meets the "
                     "vertical axis", (point_text(0, 0), sig("pt", 0, 0))))
    P = {"kind": "le2_intercepts_alt1", "mode": mode, "m": [M.numerator, M.denominator],
         "b": [Bv.numerator, Bv.denominator],
         "seg": [[lo, int(ys[0])], [hi, int(ys[1])]]}
    return text_item("le2.intercepts_alt1", "the intercepts of a line", "easy", seed,
                     stem, key, ks, wrong, rng, P, why, figure=fig)


# ================================================== le2.line_from_graph_alt1

def line_from_graph_alt1(rng: random.Random, seed: int, *, ask=None, m=None, b=None,
                         k=None, c=None, name=None, wrongs=None, scale=None) -> Item:
    """A line on a grid: name its equation, or the function it was shifted from."""
    ask = ask or rng.choice(["equation", "equation", "parameter", "shifted"])
    if ask != "equation":
        item = _relabel(G.line_from_graph(rng, seed, ask=ask, m=m, b=b, k=k, c=c,
                                          name=name, scale=scale),
                        "le2.line_from_graph_alt1", "le2_graph_line_alt1")
        if ask == "parameter":
            # the parent's stem here is an official one word for word, so practice
            # would skip every such draw (server/drill.py pinned)
            item.stem = ("The line shown in the xy-plane represents the relationship "
                         "between x and y. Which equation could define the line, where "
                         "R is a positive constant?")
        return item

    M = q(m) if m is not None else q(rng.choice(
        [rng.randint(1, 4), rng.randint(-4, -1), Q(1, rng.randint(2, 5)),
         Q(-1, rng.randint(2, 5))]))
    Bv = q(b) if b is not None else q(rng.randint(-9, 9))
    if M == 0 or Bv == 0:
        raise ItemError("the drawn line must slope and must miss the origin")
    den = M.denominator
    lo = -den * rng.randint(1, 3)
    hi = den * rng.randint(1, 3)
    ys = [M * lo + Bv, M * hi + Bv]
    if any(v.denominator != 1 for v in ys):
        raise ItemError("the drawn line must pass through lattice points")
    ylo, yhi = min(int(ys[0]), int(ys[1]), 0) - 1, max(int(ys[0]), int(ys[1]), 0) + 1
    if hi - lo > 22 or yhi - ylo > 22:
        raise ItemError("the drawn line would not fit a readable grid")
    fig = coordinate_grid(min(lo, 0) - 1, max(hi, 0) + 1, ylo, yhi,
                          segments=[((lo, int(ys[0])), (hi, int(ys[1])))])
    # the parent's three stems are official ones word for word, so practice skips
    # every such draw (server/drill.py pinned); the same question, worded otherwise
    stem = rng.choice([
        "Which equation represents the line shown in the xy-plane?",
        "The line shown is graphed in the xy-plane. Which of the following is an "
        "equation of the line?",
        "Which of the following equations defines the line shown?"])
    key = f"y = {lin_text(M, Bv)}"
    ks = sig("line", M, Bv)

    def opt(u, v):
        return (f"y = {lin_text(u, v)}", sig("line", u, v))

    rises = M > 0
    # The parent printed the inverted, the swapped-and-inverted and the swapped
    # equations: with a slope of 1/3 the key was the only option written (1/3)x.
    # Reading the slope's sign wrongly keeps the slope's own form, and goes second,
    # so a bracketed fraction is never alone and a whole slope never is either.
    wrong = [Mis("inverted the slope, counting the run for every one up instead of "
                 "the rise for every one along", opt(1 / M, Bv)),
             Mis("read the line as falling where it rises" if rises else
                 "read the line as rising where it falls", opt(-M, Bv)),
             Mis("swapped the slope and the y-intercept", opt(Bv, M)),
             Mis("swapped the slope and the y-intercept and inverted the slope along "
                 "the way", opt(Bv, 1 / M)),
             Mis("changed the sign of both the slope and the y-intercept",
                 opt(-M, -Bv)),
             Mis("counted the rise over two units along without halving it",
                 opt(2 * M, Bv))]
    P = {"kind": "le2_graph_line_alt1", "ask": "equation",
         "m": [M.numerator, M.denominator], "b": [Bv.numerator, Bv.denominator],
         "seg": [[lo, int(ys[0])], [hi, int(ys[1])]]}
    why = (f"The line meets the y-axis at {numtext(Bv)}, and from there it moves "
           f"{numtext(M.numerator)} up for every {numtext(M.denominator)} along.")
    return text_item("le2.line_from_graph_alt1", "an equation from a graph", "easy",
                     seed, stem, key, ks, wrong, rng, P, why, figure=fig)


# ================================================== le2.interpret_excess_alt2

# The parent's six situations, the four sentences of each rewritten so that the
# right one is never the longest by much: the wrong ones say as much as it does.
EXCESS_EVEN = [
    dict(count="The potter made {k} vases with the clay she bought.",
         bought="The potter bought a total of {k} pounds of clay.",
         used="The potter used a total of {k} pounds of clay to make the vases.",
         diff="The potter bought {k} more pounds of clay than she used."),
    dict(count="The florist made a total of {k} bouquets of roses.",
         bought="The florist bought a total of {k} roses for the bouquets.",
         used="The florist used a total of {k} roses to make the bouquets.",
         diff="The florist bought {k} more roses than the bouquets used."),
    dict(count="{k} students attended the workshop and were given pencils.",
         bought="The workshop leader bought a total of {k} pencils before the "
                "workshop.",
         used="The workshop leader handed out a total of {k} pencils to the "
              "students.",
         diff="The workshop leader bought {k} more pencils than she handed out."),
    dict(count="Mr. Osei built a total of {k} bookshelves from the boards.",
         bought="Mr. Osei bought a total of {k} boards for the bookshelves.",
         used="Mr. Osei used a total of {k} boards to build the bookshelves.",
         diff="Mr. Osei bought {k} more boards than the bookshelves used."),
    dict(count="The cafe baked a total of {k} cakes with the eggs it bought.",
         bought="The cafe bought a total of {k} eggs for baking the cakes.",
         used="The cafe used a total of {k} eggs to bake all of the cakes.",
         diff="The cafe bought {k} more eggs than it used to bake the cakes."),
    dict(count="{k} campers went on the hike and were each given water.",
         bought="The counselors packed a total of {k} bottles of water for the whole "
                "hike.",
         used="The counselors gave the campers a total of {k} bottles of water.",
         diff="The counselors packed {k} more bottles of water than they gave out."),
]


def interpret_excess_alt2(rng: random.Random, seed: int, *, ctx=None, a=None,
                          k=None) -> Item:
    """y - ax = k: what was bought, less what was used, is what is left over."""
    i = rng.randrange(len(EXCESS_ALT)) if ctx is None else ctx
    d, t = EXCESS_ALT[i], EXCESS_EVEN[i]
    A = int(a if a is not None else _span(rng, d["a"]))
    K = int(k if k is not None else _span(rng, d["k"]))
    if A < 2 or K < 2 or A == K:
        raise ItemError("the rate and the leftover must be different counts above one")
    eq = f"y {MINUS} {coef_text(A, 'x')} = {numtext(K)}"
    fill = dict(a=numtext(A), k=numtext(K), eq=eq)
    stem = d["stem"].format(**fill)
    opts = {r: t[r].format(**fill) for r in ("count", "bought", "used", "diff")}
    named = {"count": f"read the constant as the number of {d['what']}, but that "
                      f"number is x",
             "bought": f"read the constant as all the {d['stuff']} bought, but that "
                       f"is y",
             "used": f"read the constant as the {d['stuff']} used, but that is the "
                     f"term {A}x"}
    wrong = [Mis(named[r], (opts[r], sig(r))) for r in ("count", "bought", "used")]
    why = (f"{A}x is the {d['stuff']} used for the x {d['what']} and y is all of it, so "
           f"y {MINUS} {A}x = {K} says {K} more was bought than was used.")
    P = {"kind": "le2_excess_alt2", "ctx": i, "a": A, "k": K}
    return _guarded(text_item(
        "le2.interpret_excess_alt2", "reading a constant term", "easy", seed,
        stem, opts["diff"], sig("diff"), wrong, rng, P, why))


# ================================================== le2.coef_gap_mcq_alt2 / _alt3

def _gap_cases(a: int, span) -> dict:
    """The dearer amounts B this context allows with smaller amount a, by where the
    key B - a then lands among the named wrong answers:

      low       a < B < 2a: the gap is under a, so every named amount is above it
      mid       2a < B < 3a: a below the gap, the average and B above it
      high      B > 3a: a and the average below the gap, B and the sum above it
      multiple  B = ka, 4 <= k < a: the ratio k, a and the average all below it
    """
    lo, hi = span[0], span[1]
    step = span[2] if len(span) > 2 else 1
    bs = list(range(lo, hi + 1, step))
    return {
        "low": [b for b in bs if a < b < 2 * a],
        "mid": [b for b in bs if 2 * a < b < 3 * a and (a + b) % 2 == 0],
        "high": [b for b in bs if b > 3 * a and (a + b) % 2 == 0 and b % a != 0],
        "multiple": [b for b in bs if b % a == 0 and 4 <= b // a < a
                     and (a + b) % 2 == 0],
    }


def _gap_draw(rng, d, a, weights) -> tuple[Q, Q, str]:
    """A and B for one context. The case is drawn first, from those some A in the
    context's range can make, with `weights` (set so each letter keys 15% to 35% of
    the draws); then an A that makes it, then B. A given A keeps its own cases."""
    lo, hi = d["a"][0], d["a"][1]
    step = d["a"][2] if len(d["a"]) > 2 else 1
    As = [a] if a is not None else list(range(lo, hi + 1, step))
    table = {x: _gap_cases(int(x), d["b"]) for x in As}
    live = [c for c in ("low", "mid", "high", "multiple")
            if any(table[x][c] for x in As)]
    if not live:
        raise ItemError("no dearer amount fits this context's range")
    case = rng.choices(live, weights=[weights[c] for c in live])[0]
    A = rng.choice([x for x in As if table[x][case]])
    return q(A), q(rng.choice(table[A][case])), case


def _gap_item(rng, seed, contexts, template, kind, weights, ctx, a, b, c, wrongs):
    i = rng.randrange(len(contexts)) if ctx is None else ctx
    d = contexts[i]
    if b is not None:
        A, B, case = q(a if a is not None else _span(rng, d["a"])), q(b), None
    else:
        A, B, case = _gap_draw(rng, d, a, weights)
    if A >= B:
        raise ItemError("the second item is the one worth more")
    C = q(c) if c is not None else A * _span(rng, d["n"]) + B * _span(rng, d["n"])
    u, v = d["v"]
    eq = std_text(A, B, C, u, v)
    stem = d["stem"].format(c=numtext(C), eq=eq)
    key = B - A
    # "took both per-item amounts off the total" (C - A - B) is gone: it printed a
    # number a hundred times the key, which no one reading the question picks.
    pool = {"big": Mis(f"gave the amount for {d['big']}, not how much more it is",
                       ex(B)),
            "small": Mis(f"gave the amount for {d['small']}", ex(A)),
            "sum": Mis("added the two per-item amounts instead of subtracting",
                       ex(A + B)),
            "avg": Mis("averaged the two per-item amounts instead of subtracting",
                       ex((A + B) / 2)),
            "ratio": Mis("divided the two per-item amounts, which says how many times "
                         "as much, not how many more", ex(B / A))}
    if wrongs:
        order = list(wrongs)
    elif case == "low":
        order = ["big", "small", "sum"]
    elif case == "mid":
        order = ["small"] + rng.sample(["big", "sum", "avg"], 3)
    elif case == "high":
        order = ["small", "avg", rng.choice(["big", "sum"])]
    elif case == "multiple":
        order = ["ratio", "small", "avg"]
    else:
        order = ["big", "small", "sum", "avg", "ratio"]
    mistakes = [pool[k] for k in order if k in pool]
    mistakes = [m for m in mistakes if float(m.value) > 0 and m.value != ex(key)
                and q(m.value).denominator == 1][:3]
    if len({m.value for m in mistakes}) < 3:
        raise ItemError("too few distinct wrong answers")
    unit = d["unit"][:-1] if key == 1 else d["unit"]
    why = (f"{u} counts {d['smalls']} and {v} counts {d['bigs']}, so {numtext(A)} and "
           f"{numtext(B)} are the amounts for one of each; the difference is "
           f"{numtext(key)} {unit}.")
    P = {"kind": kind, "ctx": i, "a": _r(A), "b": _r(B), "c": _r(C)}
    choices, latex, reasons, letter = choose(ex(key), mistakes, rng, signed=True,
                                             fillers="shift", named_only=True,
                                             fmt_value=lambda x: numtext(q(x)))
    return Item(template, "reading a coefficient", "medium", seed, stem, "mcq", ex(key),
                letter, why, choices, reasons, latex, params=P)


GAP_WEIGHTS = {"low": 1, "mid": 1, "high": 1, "multiple": 1}
GAP_ALT_WEIGHTS = {"low": 1, "mid": 1, "high": 1, "multiple": 1}


def coef_gap_mcq_alt2(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                      c=None, wrongs=None) -> Item:
    """How much more the second item is worth than the first (le2.coef_gap_mcq's
    situations), with the key spread over the four letters."""
    return _gap_item(rng, seed, GAP, "le2.coef_gap_mcq_alt2", "le2_coef_gap_alt2",
                     GAP_WEIGHTS, ctx, a, b, c, wrongs)


def coef_gap_mcq_alt3(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                      c=None, wrongs=None) -> Item:
    """How much more the second item is worth than the first (le2.coef_gap_mcq_alt1's
    situations), without the total-minus option."""
    return _gap_item(rng, seed, GAP_ALT, "le2.coef_gap_mcq_alt3", "le2_coef_gap_alt3",
                     GAP_ALT_WEIGHTS, ctx, a, b, c, wrongs)


# ================================================== le2.context_substitute_alt1

def _short_decimal(v) -> bool:
    """A value the page can print as a decimal of at most two places."""
    d = q(v).denominator
    return 100 % d == 0


def _decimal(v) -> str:
    return dec(q(v))


def context_substitute_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                            given=None, other=None, times=None, n1=None, n2=None,
                            u1=None, u2=None) -> Item:
    """No equation is printed: the student writes one from the words and solves it."""
    i = rng.randrange(len(V.CONTEXT)) if ctx is None else ctx
    d = V.CONTEXT[i]
    shape = d["shape"]
    if d["fmt"] == "spr":
        return _relabel(V.context_substitute(rng, seed, ctx=i, a=a, b=b, given=given,
                                             other=other),
                        "le2.context_substitute_alt1", "le2_context_alt1")

    if shape == "counts":
        step = d.get("step", 1)
        A = q(a) if a is not None else q(rng.randrange(int(d["alo"]), int(d["ahi"]) + 1,
                                                       step))
        B = q(b) if b is not None else q(rng.randrange(int(d["alo"]), int(d["ahi"]) + 1,
                                                       step))
        if A == B or A <= 0 or B <= 0:
            raise ItemError("the two rates must differ")
        if d.get("money") and A < B:
            A, B = B, A
        g = q(given) if given is not None else q(rng.randint(int(d["glo"]),
                                                             int(d["ghi"])))
        o = q(other) if other is not None else q(rng.randint(int(d["tlo"]),
                                                             int(d["thi"])))
        ah, bh = A, B
        if d.get("per30"):
            A, B = 2 * A, 2 * B
        C = A * o + B * g
        key = o
        part, left = B * g, C - B * g
        hr = "hour" if g == 1 else "hours"
        stem = d["stem"].format(a=numtext(A), b=numtext(B), c=numtext(C),
                                given=numtext(g), ah=numtext(ah), bh=numtext(bh), hr=hr)
        why = d["why"].format(a=numtext(A), b=numtext(B), c=numtext(C),
                              given=numtext(g), part=numtext(part), left=numtext(left),
                              ah=numtext(ah), bh=numtext(bh), hr=hr)
        known = d["known"].format(a=numtext(A), b=numtext(B))
        mistakes = [(f"gave the number of {known} the question already states", g),
                    ("gave what one of the kind asked about is worth rather than how "
                     "many there are", A),
                    ("gave what one of the other kind is worth", B),
                    ("took the other kind off the total but never divided", left),
                    ("subtracted the number of the other kind rather than what they "
                     "account for", (C - g) / A),
                    ("divided the total by the rate asked about without taking off the "
                     "other kind", C / A),
                    ("gave what the other kind accounts for in total rather than how "
                     "many of the kind asked about there are", B * g),
                    ("took the number of the other kind off the total instead of what "
                     "they account for, and never divided", C - g)]
        if d.get("per30"):
            mistakes = [("used the half-hour figures as if they were hourly rates",
                         (C - bh * g) / ah),
                        ("divided the whole total by the half-hour hiking figure, "
                         "leaving the bicycling out", C / ah),
                        ("left the bicycling out of the total", C / A),
                        ("used the half-hour figure for the hiking only",
                         (C - B * g) / ah),
                        # the parent went on to the counts frames' list here, which
                        # offers calories (a rate, a total) as a number of hours
                        mistakes[0]]
            # all five are named; which three print is drawn, so the bicycling hours
            # (often under the key) print as often as the half-hour slips over it
            mistakes = rng.sample(mistakes, len(mistakes))
        P = {"kind": "le2_context_alt1", "shape": shape,
             "a": [A.numerator, A.denominator], "b": [B.numerator, B.denominator],
             "c": [C.numerator, C.denominator], "given": [g.numerator, g.denominator]}
    elif shape == "ratio":
        k = q(times) if times is not None else q(rng.randint(2, 4))
        A = q(a) if a is not None else Q(rng.randrange(25, 400), 100)
        B = q(b) if b is not None else Q(rng.randrange(25, 400), 100)
        base = q(other) if other is not None else q(rng.randint(2, 9))
        block = A + k * B
        C = base * block
        key = k * base
        if k <= 1 or A <= 0 or B <= 0:
            raise ItemError("the celery has to outnumber the potatoes")
        words = {2: "twice", 3: "three times", 4: "four times"}[int(k)]
        stem = d["stem"].format(a=dec(A, 2), b=dec(B, 2), c=dec(C, 2), times=words)
        why = d["why"].format(times=words, pounds=numtext(k), block=dec(block, 2),
                              c=dec(C, 2), base=numtext(base))
        # the potatoes always print (below the key); two of the next three, drawn,
        # put the key at B or C: adding k falls below it, the two kinds together
        # above it, and the price of a pound with its celery either side
        extra = {"addk": (f"added {numtext(k)} to the pounds of potatoes instead of "
                          f"multiplying them by {numtext(k)}", base + k),
                 "both": ("gave the pounds of potatoes and celery together",
                          base * (k + 1)),
                 "block": ("gave what one pound of potatoes costs once the celery "
                           "bought with it is counted", block)}
        mistakes = [("gave the pounds of potatoes rather than the pounds of celery",
                     base)] + [extra[x] for x in rng.sample(sorted(extra), 3)] + [
                    ("divided the total by the two prices added, as though equal "
                     "amounts of each were bought", C / (A + B)),
                    ("divided the total by the price of celery alone", C / B),
                    ("divided the total by the price of potatoes alone, leaving the "
                     "celery out", C / A),
                    ("priced every pound at the celery's price", k * C / (B * (1 + k)))]
        P = {"kind": "le2_context_alt1", "shape": shape,
             "a": [A.numerator, A.denominator], "b": [B.numerator, B.denominator],
             "c": [C.numerator, C.denominator], "k": [k.numerator, k.denominator]}
    else:
        N1 = int(n1 if n1 is not None else rng.randint(2, 8))
        N2 = int(n2 if n2 is not None else rng.randint(2, 6))
        U1 = q(u1) if u1 is not None else q(rng.randrange(60, 400))
        U2 = q(u2) if u2 is not None else q(rng.randrange(2, 90))
        C = N1 * U1 + N2 * U2
        key = U2
        part, left = N1 * U1, N2 * U2
        stem = d["stem"].format(n1=N1, n2=N2, c=numtext(C), u1=numtext(U1))
        why = d["why"].format(n1=N1, n2=N2, part=numtext(part), left=numtext(left))
        mistakes = [("did not divide by the number of bananas", left),
                    ("gave the calcium the ice cream contributes", part),
                    ("subtracted the calcium in one cup rather than in all of them",
                     (C - U1) / N2),
                    ("gave the calcium in one cup of ice cream", U1),
                    ("divided the whole total by the number of bananas", C / N2),
                    # every one of the parent's five lands above the key; these two
                    # divide the bananas' share by too many, and land under it
                    ("divided the bananas' share by the number of cups of ice cream "
                     "instead of the number of bananas", left / N1),
                    ("divided the bananas' share by the cups and the bananas together",
                     left / (N1 + N2))]
        mistakes = rng.sample(mistakes, len(mistakes))
        P = {"kind": "le2_context_alt1", "shape": shape, "n1": N1, "n2": N2,
             "u1": [U1.numerator, U1.denominator],
             "c": [q(C).numerator, q(C).denominator]}

    keyx = ex(key)
    if float(keyx) <= 0:
        raise ItemError("the quantity asked for must be positive")
    # a wrong value prints as the source items print one (9.5, 8.75, 2.5), so a value
    # with no decimal of two places or fewer is no option anyone would be shown
    mistakes = [(r, v) for r, v in mistakes if _short_decimal(v)]
    named = V._named(key, mistakes, d.get("whole", False))
    if len(named) < 3:
        raise ItemError("these numbers leave too few of the named mistakes to choose "
                        "three distinct wrong answers from")
    choices, latex, reasons, letter = choose(keyx, named, rng, signed=True,
                                             fillers="shift", named_only=True,
                                             fmt_value=_decimal)
    return Item("le2.context_substitute_alt1", "writing and solving an equation",
                "medium", seed, stem, "mcq", keyx, letter, why, choices, reasons, latex,
                params=P)
