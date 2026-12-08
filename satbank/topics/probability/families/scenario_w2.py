"""Scenario-driven siblings, task 3 wave 2 (spec/meeting-2026-12-07/scenarios/WAVE2.md): the served parent's
mathematics and named wrong answers, with the situation drawn from the shared scenario library
(satbank/scenarios), one case per seed. Pattern: linear_equations_in_two_variables/families/scenario.py.

  prob.two_way.marginal_alt3   P(one category) off a two-way table, over the whole sample (easy, MCQ and grid-in);
                               survey cases, laid out as group T5's survey tables (families/scenario.py: the trait
                               Yes or No against the round each member was chosen in). Parent
                               prob.two_way.marginal, served through its corrected sibling marginal_alt2
                               (families/fictional.py), whose named mistakes and key placement this keeps.
  prob.symbolic_alt1           n of one kind and k of another were sold; the probability that a randomly chosen
                               item is of a named kind, in terms of n (easy, MCQ); two_item cases. Parent
                               prob.symbolic (families/simple.py), whose named pool this keeps.
  prob.rate_share_alt1         a steady rate and a job of a given size; the fraction of the job done in the first
                               d units of time (medium, MCQ); rate cases that count things. Parent prob.rate_share
                               (families/simple.py), whose named pool this keeps.

The case never reaches the audit: params carry the numbers (and `case` for the record).
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....item import ItemError
from ....scenarios import draw, fill, pick, units
from ..values import griddable, mcq, pick as pick_named, reduced, spr, text_mcq
from ..world import Event
from .scenario import _PLACE, _params, _surface, _survey
from .simple import order_of
from .traps import GRID_NOTE, _as_spr, _fmt, _place
from .twoway import guard_surface, render
from .variety import _salt

__all__ = ["marginal_alt3", "symbolic_alt1", "rate_share_alt1"]

WAVE = "s1"     # the scenario wave these templates read; never changes once shipped


# ================================================================ prob.two_way.marginal_alt3 (survey)

def marginal_alt3(rng: random.Random, seed: int, *, case_id=None, k=None, split=None, sample=None, share=None,
                  population=None, ask=None, cj=None, surface=None, places=None, frame=None, margins=None,
                  fmt=None, tier="easy"):
    """P(Yes), P(No) or P(round j): one row or one column total over the whole sample."""
    name = "prob.two_way.marginal_alt3"
    _salt(rng, 11)
    S, pop = _survey(rng, seed, name, case_id, k, split, sample, share, population)
    T, N = S.T, S.N
    fmt = _fmt(name, seed, fmt)
    margins = rng.random() < 0.6 if margins is None else margins
    ask = ask or rng.choice(("yes", "yes", "no", "col"))
    cj = rng.randrange(S.k) if cj is None else cj
    if ask == "yes":
        ev, num = Event(rows=(0,)), T.row_total(0)
    elif ask == "no":
        ev, num = Event(rows=(1,)), T.row_total(1)
    else:
        ev, num = Event(cols=(cj,)), T.col_total(cj)
    surface, places = _surface(rng, fmt, surface, places)
    if not 0 < num < N:
        raise ItemError("a probability of 0 or 1 is not what this question asks")
    guard_surface(num, N, surface, places, False)

    def val(a, b):
        return render(a, b, surface, places) if 0 < a < b else None

    # the No row is named by the table's own label: a case's trait may be in the past tense ("were giving
    # blood"), so "do not {trait}" cannot be written
    no_row = f"{S.many} in the No row"
    what = {"yes": S.g_yes(), "no": no_row, "col": S.g_col(cj)}[ask]
    pool = [("not", f"found the probability of the complement, the {N - num:,} {S.many} the question does "
                    f"not count", val(N - num, N)),
            ("one", f"treated the answer as one {S.one} out of the {N:,}", val(1, N))]
    if ask == "col":
        pool.append(("row0", f"used the number of {S.g_yes()} instead of the number of {what}",
                     val(T.row_total(0), N)))
        pool.append(("row1", f"used the number of {no_row} instead of the number of {what}",
                     val(T.row_total(1), N)))
        for j in range(S.k):
            if j != cj:
                pool.append((f"col{j}", f"used the number of {S.g_col(j)} instead of the number of {what}",
                             val(T.col_total(j), N)))
        for i in (0, 1):
            pool.append((f"cell{i}{cj}", f"read a single cell of the table, {('Yes', 'No')[i]} and "
                                         f"{S.cols[cj]}, instead of the whole column total",
                         val(T.cells[i][cj], N)))
            pool.append((f"cell{i}{cj}/row", f"read the cell for {('Yes', 'No')[i]} and {S.cols[cj]} and "
                                              f"divided it by its own row total instead of by the {N:,} "
                                              f"{S.many}", val(T.cells[i][cj], T.row_total(i))))
    else:
        r = 0 if ask == "yes" else 1
        for j in range(S.k):
            pool.append((f"col{j}", f"used the number of {S.g_col(j)} instead of the number of {what}",
                         val(T.col_total(j), N)))
            pool.append((f"col{j}/", f"divided the number of {what} by the number of {S.g_col(j)} instead "
                                     f"of by the {N:,} {S.many}", val(num, T.col_total(j))))
        for j in range(S.k):
            pool.append((f"cell{r}{j}", f"read a single cell of the table, {('Yes', 'No')[r]} and "
                                        f"{S.cols[j]}, instead of the whole row total", val(T.cells[r][j], N)))
            pool.append((f"cell{r}{j}/col", f"read the cell for {('Yes', 'No')[r]} and {S.cols[j]} and "
                                            f"divided it by its own column total instead of by the {N:,} "
                                            f"{S.many}", val(T.cells[r][j], T.col_total(j))))
    # the corrected sibling's order of preference: the other margin, the complement, one unit, a single cell
    prefer = ["col0", "col1", "row0", "row1", "not", "one", f"cell0{cj}", f"cell1{cj}", "cell00", "cell10",
              "cell01/col", "cell00/col"]
    pool.sort(key=lambda t: prefer.index(t[0]) if t[0] in prefer else len(prefer))

    lead = (f"To the nearest {_PLACE[places]}, what percent" if surface == "percent" else "What fraction")
    frame = frame or ("select" if ask == "no" else rng.choice(("fraction", "select")))
    if frame == "fraction" and ask == "no":
        raise ItemError("the fraction frame would have to conjugate the case's trait")
    if frame == "fraction":
        q = (f"{lead} of the {N:,} {S.many} {S.trait}?" if ask == "yes"
             else f"{lead} of the {N:,} {S.many} were {S.chosen(cj)}?")
    else:
        tail = {"yes": f"is one of the {S.many} that {S.trait}",
                "no": f"is not one of the {S.many} that {S.trait}",
                "col": f"was {S.chosen(cj)}"}[ask]
        q = (f"If one of the {N:,} {S.many} is selected at random, what is the probability that the selected "
             f"{S.one} {tail}?")
    stem = f"{S.intro(pop)} {q}"
    key = render(num, N, surface, places)
    P = _params("prob_marginal_alt3", S, ev, Event(), surface, places)
    said = {"yes": S.trait, "no": "are in the No row", "col": f"were {S.chosen(cj)}"}[ask]
    rationale = (f"{num:,} of the {N:,} {S.many} {said}, so the "
                 f"{'percent' if surface == 'percent' else 'probability'} is {key.plain()}.")
    table = S.printed(margins)
    if fmt == "spr":
        if not griddable(Q(num, N)):
            raise ItemError("this probability is not enterable in five characters")
        return spr(name, "two-way table", tier, seed, stem + GRID_NOTE, Q(num, N), rationale,
                   params=P, table=table, mistakes=_as_spr(pool))
    chosen = _place(name, seed, key, pool)
    return mcq(name, "two-way table", tier, seed, stem, key, chosen, rng, rationale, params=P, table=table)


# ================================================================ prob.symbolic_alt1 (two_item)

_SOLD = re.compile(r"^the number of (.+) sold$")


def _sold_pair(case) -> bool:
    """Cases whose two counts are things sold, so 'n {plural} and k {plural} were sold' reads true."""
    return bool(_SOLD.match(case.text["a_def"]) and _SOLD.match(case.text["b_def"]))


def symbolic_alt1(rng: random.Random, seed: int, *, case_id=None, k=None, n_first=None, ask_first=None,
                  wrongs=None, tier="easy"):
    """n of one item and k of another were sold; the probability of selecting a named one, in terms of n."""
    case = pick(rng, "two_item", upto=WAVE, where=lambda c: _sold_pair(c) and (case_id is None or c.id == case_id))
    n_first = rng.choice((True, False)) if n_first is None else n_first
    # n stands for the a items (named first) or the b items; k is drawn from the other item's own range
    k = int(k) if k is not None else int(draw(rng, case, "n_b" if n_first else "n_a"))
    ask_first = rng.choice((True, False)) if ask_first is None else ask_first
    pa, pb = _SOLD.match(case.text["a_def"]).group(1), _SOLD.match(case.text["b_def"]).group(1)
    one_a, one_b = case.text["a_one"], case.text["b_one"]
    sold = f"n {pa} and {k:,} {pb}" if n_first else f"{k:,} {pa} and n {pb}"
    want_one, other_one = (one_a, one_b) if ask_first else (one_b, one_a)
    other_many = pb if ask_first else pa
    # top: the count of the kind asked about; bottom: the other kind's count
    asked_is_n = ask_first == n_first
    top, bottom = ("n", f"{k:,}") if asked_is_n else (f"{k:,}", "n")
    key = f"{top}/(n + {k:,})"
    # the case's own plurals, never "items": a car wash sells washes (blind solve W2small, Q042 and Q052)
    stem = (f"{fill(case, 'setup')} On one day, {sold} were sold. If one of the {pa} and {pb} sold that day is "
            f"selected at random, what is the probability of selecting {units.an(want_one)} {want_one}, in terms "
            f"of n?")
    pool = {
        "over_other": (f"divided by the number of {other_many} sold instead of by all n + {k:,} sold",
                       f"{top}/{bottom}"),
        "inverted": ("inverted the fraction", f"{bottom}/{top}"),
        "other_over_total": (f"found the probability of selecting {units.an(other_one)} {other_one} instead",
                             f"{bottom}/(n + {k:,})"),
        "total_over": ("put the total on top of the count instead of underneath", f"(n + {k:,})/{top}"),
    }
    P = {"kind": "prob_symbolic_alt1", "k": k, "ask_first": bool(asked_is_n), "case": case.id}
    rationale = (f"The {pa} and {pb} sold that day number n + {k:,}, and {top} of them are the kind asked about, "
                 f"so the probability is {key}.")
    wrong = pick_named(pool, wrongs or order_of(pool, ["over_other", "inverted", "other_over_total"]), wrongs)
    return text_mcq("prob.symbolic_alt1", "counting", tier, seed, stem, key, wrong, rng, rationale, params=P)


# ================================================================ prob.rate_share_alt1 (rate)

_COUNTED = re.compile(r"^the number of ([a-z]+) (the .+)$")
# how long one day's work runs, in the rate's own time unit
# (a day's work at hourly rates stays within about 8 straight hours: 12 hours of laying bricks without a break is not
# a day's work; blind solve W2small, Q088 and Q096)
_LONG = {"minute": (20, 25, 30, 40, 45, 50, 60, 75, 80, 90, 100, 120), "hour": (4, 5, 6, 7, 8)}


def _counted(case) -> bool:
    """Rate cases that count things over minutes or hours: '{rate} bottles per minute', y_def 'the number of
    bottles the machine fills'. The clause after the noun ('the machine fills') is reused as is."""
    r = case.roles["rate"]
    m = _COUNTED.match(case.text["y_def"])
    # an "about" rate ("translates about 275 words per hour") cannot give an exact fraction
    return (r.unit == "count" and r.per in _LONG and m is not None and m.group(1) != "times"
            and case.sign == 1 and not re.search(r"\babout\b", case.text["setup"]))


def rate_share_alt1(rng: random.Random, seed: int, *, case_id=None, rate=None, span=None, all_x=None,
                    wrongs=None, tier="medium"):
    """A steady rate for one day's work of all_x units of time; what fraction is done in the first d units?"""
    case = pick(rng, "rate", upto=WAVE, where=lambda c: _counted(c) and (case_id is None or c.id == case_id))
    per = case.roles["rate"].per
    rate = Q(rate) if rate is not None else draw(rng, case, "rate")
    if rate.denominator != 1:
        raise ItemError("the rate is not a whole number of things")
    rate = int(rate)
    all_x = int(all_x) if all_x is not None else rng.choice(_LONG[per])
    span = int(span) if span is not None else rng.randint(2, 12)
    if not 2 <= span < all_x:
        raise ItemError("the first stretch must be shorter than the whole day's work")
    total = rate * all_x
    lo, hi = case.limits.get("y", (0, 10 ** 9))
    if not Q(str(lo)) <= total <= Q(str(hi)):
        raise ItemError("the day's total is outside what this situation holds")
    noun, clause = _COUNTED.match(case.text["y_def"]).groups()
    t_unit = units.unit(per)
    num = rate * span
    key = reduced(Q(num, total))
    scaled = total // 1_000 if total % 1_000 == 0 else None
    d_txt = units.qty(span, per)
    pool = {
        "one_over_days": (f"gave one over the {d_txt} instead of the share of the whole day's work", (1, span)),
        "one_day": (f"found the share of the work done in a single {t_unit.one}", (rate, total)),
        "days_over_scaled": (f"read {total:,} as {scaled} and divided the {d_txt} by it",
                             (span, scaled) if scaled else (0, 0)),
        "days_over_all": (f"divided the {d_txt} by the {rate:,} {noun} done each {t_unit.one} rather than by the "
                          f"{all_x} {t_unit.many} the whole day's work takes", (span, rate)),
        "complement": (f"found the share of the work still left after the first {d_txt}", (total - num, total)),
        "done_over_left": (f"compared the {num:,} {noun} done in the first {d_txt} with the {total - num:,} still to "
                           f"do, instead of with the whole day's {total:,}", (num, total - num)),
    }
    stem = (f"{fill(case, 'setup', {'rate': rate})} On a certain day, {clause} {total:,} {noun} in all, working "
            f"at this rate the whole time. What fraction of that day's work is complete at the end of the first "
            f"{d_txt}?")
    P = {"kind": "prob_rate_share_alt1", "rate": rate, "total": total, "days": span, "case": case.id}
    rationale = (f"In the first {d_txt}, {rate:,} × {span} = {num:,} of the {total:,} {noun} are done, so the "
                 f"fraction of the day's work complete is {key.plain()}.")
    if wrongs:
        mistakes = [(why, reduced(Q(a, b))) for why, (a, b) in pick_named(pool, wrongs, wrongs) if b]
    else:
        # the parent's order of preference, then the added mistake; the key goes to the seed's letter
        # (traps._place: values strictly between 0 and 1, none a giveaway)
        order = order_of(pool, ["one_over_days", "one_day", "days_over_scaled", "days_over_all", "complement"])
        mistakes = _place("prob.rate_share_alt1", seed, key,
                          [(t, pool[t][0], reduced(Q(*pool[t][1]))) for t in order if pool[t][1][1]])
    return mcq("prob.rate_share_alt1", "counting", tier, seed, stem, key, mistakes, rng, rationale, params=P)
