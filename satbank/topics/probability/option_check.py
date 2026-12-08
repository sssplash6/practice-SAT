#!/usr/bin/env python3
"""Decide every printed option from the printed page.

The gate only ever asks whether the key is right. It never reads a *wrong*
option as mathematics, so an item with two correct options passes all seven
checks and reaches a student as a question with no defensible answer. This
file closes that hole for Probability, and it closes a second one the gate
cannot see at all: **a printed table that does not add up**. A table whose
rows and columns disagree with their own margins is a question nobody can
answer, and no check in `satbank/` reads a table as arithmetic.

What it does, and what it is allowed to look at
-----------------------------------------------

`item.params` is never read. Not once -- `grep params option_check.py` returns
nothing but this sentence. Everything below comes from what the page shows:
`item.table` (the printed rows, including the printed margins), `item.stem`,
`item.choices` and `item.answer`.

1. **Closure.** The printed table is added up again from its own interior
   cells: every row must reach its printed row total, every column its printed
   column total, and the two margins must meet at the printed grand total. A
   column of percentages must reach the 100% it prints.

2. **The question.** The last sentence of the stem is parsed into an *event*
   clause and, where there is one, a *condition* clause. Each clause is then
   matched against the table's **printed labels** -- not against any phrase
   this topic's `world.py` holds -- by stemmed token containment, with a
   numeric reading for interval labels so that "at least 10 years of age"
   resolves to the columns 10-19 years and 20+ years. A label whose tokens are
   a proper subset of another matched label's is dropped, which is what keeps
   "Has bicycle paths" from being read out of "does not have bicycle paths".

3. **Every option.** Each printed option is parsed to an exact `Fraction`
   (12/16, 1/4, 0.40, 13.3%, or a count) and compared with the value the cells
   give. Exactly one option must be correct and it must be the keyed one. For
   a stem that says *closest*, the keyed option must be strictly nearer the
   exact value than every other -- rounding the key correctly is not the same
   thing, because the student compares against the four numbers on the page.

4. **Grid-ins.** The printed answer is recomputed from the page and must also
   fit the digital SAT's five characters.

Independence, and how far it goes
---------------------------------

The reader shares no function with any template. It re-implements the table
arithmetic, the rounding, the option parsing and the reading of the question.
The one thing it takes from `world.py` is the list of scenarios, and only in
`--selftest`, to prove that every scenario's English resolves to the
categories it names -- which is a test *of* `world.py`, not a use of it.

Run it:

    python3 satbank/topics/probability/option_check.py            # a volume sweep
    python3 satbank/topics/probability/option_check.py --selftest # the fault proofs
"""

from __future__ import annotations

import argparse
import math
import os
import re
import sys
from fractions import Fraction as Q

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.abspath(__file__))))))

from satbank.exact import MINUS
from satbank.item import ItemError                                  # noqa: E402
from satbank.registry import generate                               # noqa: E402
from satbank.topic import load_topics                               # noqa: E402

LETTERS = "ABCD"
GRID_CHARS = 5


# ------------------------------------------------------------------- words

_IRREGULAR = {"has": "have", "have": "have", "having": "have", "had": "have",
              "do": "do", "does": "do", "did": "do", "doing": "do",
              "is": "be", "are": "be", "was": "be", "were": "be", "be": "be",
              "been": "be", "am": "be", "men": "man", "women": "woman",
              "people": "person", "an": "a", "the": "the",
              # a printed label negates with "No", a sentence with "not"; they
              # are one token here, or "No state income tax" gets read out of
              # "does not have a state-level income tax", the opposite row
              "no": "not", "not": "not", "none": "not"}


def stem_word(w: str) -> str:
    """One spelling for the morphological variants this topic actually uses.

    Crude on purpose, and exact where it matters: both the printed label and
    the sentence go through it, so what counts is that "purchased"/"purchase",
    "males"/"male" and "maples"/"maple" land on the same token, not that the
    token is a real word. The trailing "e" comes off last, because "purchased"
    loses a "d" and "maples" an "s" and the two rules must not disagree.
    """
    if w in _IRREGULAR:
        return _IRREGULAR[w]
    if w.endswith("ies") and len(w) > 4:
        w = w[:-3] + "y"
    elif w.endswith("ing") and len(w) > 5:
        w = w[:-3]
    elif w.endswith("ed") and len(w) > 4:
        w = w[:-2]
    elif w.endswith("es") and len(w) > 4:
        w = w[:-2]
    elif w.endswith("s") and not w.endswith("ss") and len(w) > 3:
        w = w[:-1]
    return w.rstrip("e") if len(w) > 3 else w


def tokens(text: str) -> list[str]:
    """A phrase as a list of stemmed tokens, in order.

    Nothing is discarded as a stop word: "not", "no" and a bare "a" are
    exactly the tokens that tell two printed labels apart, and a filter that
    drops them makes the reader agree with the wrong column without
    complaining.
    """
    t = str(text).replace(",", "").replace(MINUS, "-")
    t = re.sub(r"[\u2013\u2014/\-]", " ", t)
    # A one-character token keeps its case. "Group A" and "Site B" are labels
    # whose whole identity is that letter, and lower-casing them makes the
    # article in "a flower from site B" match the column Site A. Everything
    # longer is folded, because nothing else depends on case.
    return [w if len(w) == 1 and w.isalpha() else stem_word(w.lower())
            for w in re.findall(r"[A-Za-z0-9$+]+", t)]


def words(text: str) -> set[str]:
    return set(tokens(text))


# "Number of weekdays" is a column heading, not a sentence, and the prose that
# names it never says "number of". These are dropped from the LABEL only; a
# clause keeps every word it has, so nothing the stem says is thrown away.
LABEL_NOISE = {"number", "of", "the", "total"}


def label_words(label: str) -> set[str]:
    return {w for w in tokens(label) if w not in LABEL_NOISE}


def label_tokens(label: str) -> list[str]:
    return [w for w in tokens(label) if w not in LABEL_NOISE]


SLACK = 4       # how far a label's words may be spread before it is not that label


def spread(needle: list[str], hay: list[str]) -> int | None:
    """The shortest run of the clause that holds every word of the label.

    Containment alone is not enough when both axes of a table are numbered.
    The column "2 out of 5" has the words 2, out and 5, and so does the
    sentence "...a score of 0 out of 5 received that score on Day 2" -- with
    the 2 nine words away from the other two. A label is only being *named*
    when its words stand together, so the run has to be about as long as the
    label is.
    """
    need = set(needle)
    marks = sorted((i, h) for i, h in enumerate(hay) if h in need)
    if {h for _, h in marks} != need:
        return None
    seen, lo, best = {}, 0, None
    for hi, (pos, tok) in enumerate(marks):
        seen[tok] = seen.get(tok, 0) + 1
        while len(seen) == len(need):
            width = pos - marks[lo][0] + 1
            best = width if best is None else min(best, width)
            drop = marks[lo][1]
            seen[drop] -= 1
            if not seen[drop]:
                del seen[drop]
            lo += 1
    return best


# ---------------------------------------------------------------- intervals

INF = math.inf


def label_span(label: str):
    """A printed label read as a range of numbers, or None."""
    t = label.replace(",", "")
    m = re.search(r"(\d+)\s*[–—-]\s*(\d+)", t)
    if m:
        return float(m.group(1)), float(m.group(2))
    m = re.search(r"(\d+)\s*\+", t)
    if m:
        return float(m.group(1)), INF
    m = re.fullmatch(r"\s*(\d+)\s*[A-Za-z]*\s*", t)
    if m:
        return float(m.group(1)), float(m.group(1))
    return None


COMPARE = [
    (r"\bat least (\d[\d,]*)", lambda n: (n, INF)),
    (r"\b(\d[\d,]*) or more\b", lambda n: (n, INF)),
    (r"\bat or above (\d[\d,]*)", lambda n: (n, INF)),
    (r"\bmore than (\d[\d,]*)", lambda n: (n + 1e-9, INF)),
    (r"\bgreater than (\d[\d,]*)", lambda n: (n + 1e-9, INF)),
    (r"\bafter (\d[\d,]*)", lambda n: (n + 1e-9, INF)),
    (r"\bless than (\d[\d,]*)", lambda n: (-INF, n - 1e-9)),
    (r"\bunder (\d[\d,]*)", lambda n: (-INF, n - 1e-9)),
    (r"\bbelow (\d[\d,]*)", lambda n: (-INF, n - 1e-9)),
    (r"\bbefore (\d[\d,]*)", lambda n: (-INF, n - 1e-9)),
    (r"\bno more than (\d[\d,]*)", lambda n: (-INF, n)),
    (r"\bat most (\d[\d,]*)", lambda n: (-INF, n)),
]
RANGE = re.compile(r"\bfrom (\d[\d,]*) to (\d[\d,]*)|\bbetween (\d[\d,]*) and "
                   r"(\d[\d,]*)")


def clause_span(clause: str):
    """A clause read as a comparison, or None. "at least 10 years" -> [10, inf)."""
    m = RANGE.search(clause)
    if m:
        a, b = (m.group(1), m.group(2)) if m.group(1) else (m.group(3), m.group(4))
        return float(a.replace(",", "")), float(b.replace(",", ""))
    for pat, make in COMPARE:
        m = re.search(pat, clause, re.I)
        if m:
            return make(float(m.group(1).replace(",", "")))
    return None


# ------------------------------------------------------------ label matching

def match_labels(clause: str, labels: list[str]) -> tuple[int, ...]:
    """Which printed labels the clause names, read off the clause alone.

    Three readings, in order, and the first that finds anything wins.

    1. **A comparison over interval labels.** "at least 10 years of age" is
       not a label and never will be; it is a cut through the columns
       0-9 years, 10-19 years and 20+ years, and it names the two whose
       ranges lie inside it. Tried first, because "before 2010" contains the
       token 2010 and would otherwise be read as the 2010 column itself.
    2. **Containment, within a short run.** Every token of the label appears
       in the clause, in any order but close together, which is what matches
       the row "Gasoline not purchased" to "did not purchase gasoline". A
       one-character token keeps its case, so the article in "a flower from
       site B" is not read as the column Site A; and the words have to stand
       together, so the column "2 out of 5" is not read out of "a score of 0
       out of 5 received that score on Day 2".

    A label whose tokens are a proper subset of another matched label's is
    then dropped: "Has bicycle paths" sits inside "does not have bicycle
    paths" and is not what that clause means.
    """
    span = clause_span(clause)
    spans = [label_span(lab) for lab in labels]
    # the numeric reading applies only to an axis that is *entirely* intervals.
    # "1 visit" reads as the number 1, so "less than 40 years old" was matching
    # the visits column of a table whose ages are rows -- a cut through an axis
    # that is not ordered at all.
    if span is not None and len(labels) > 1 and all(t is not None for t in spans):
        lo, hi = span
        out = [i for i, t in enumerate(spans) if lo <= t[0] and t[1] <= hi]
        if out:
            return tuple(out)
    cw, ct = words(clause), tokens(clause)

    def named(lab: str) -> bool:
        lw = label_words(lab)
        if not lab.strip() or not lw or not lw <= cw:
            return False
        run = spread(label_tokens(lab), ct)
        return run is not None and run <= len(lw) + SLACK

    hit = [(i, label_words(lab)) for i, lab in enumerate(labels) if named(lab)]
    return tuple(sorted(i for i, w in hit
                        if not any(w < w2 for j, w2 in hit if j != i)))


# --------------------------------------------------------------- the table

def cell_value(text: str):
    t = str(text).replace(",", "").replace("%", "").strip()
    try:
        return int(t)
    except ValueError:
        return None


class Printed:
    """A two-way table as the page prints it, re-added from its own cells."""

    def __init__(self, rows):
        head = rows[0]
        self.margins = head[-1].strip() == "Total" and rows[-1][0].strip() == "Total"
        body = rows[1:-1] if self.margins else rows[1:]
        self.col_labels = [c for c in (head[1:-1] if self.margins else head[1:])]
        self.row_labels = [r[0] for r in body]
        self.cells = [[cell_value(v) for v in r[1:1 + len(self.col_labels)]]
                      for r in body]
        self.row_total = ([cell_value(r[-1]) for r in body] if self.margins
                          else None)
        self.col_total = ([cell_value(v) for v in rows[-1][1:-1]] if self.margins
                          else None)
        self.grand = cell_value(rows[-1][-1]) if self.margins else None
        self.hidden = [(i, j) for i, r in enumerate(self.cells)
                       for j, v in enumerate(r) if v is None]

    @property
    def nr(self):
        return len(self.cells)

    @property
    def nc(self):
        return len(self.col_labels)

    def total(self) -> int:
        return sum(v for r in self.cells for v in r if v is not None)

    def count(self, rows, cols) -> int:
        rows = range(self.nr) if rows is None else rows
        cols = range(self.nc) if cols is None else cols
        return sum(self.cells[i][j] for i in rows for j in cols)

    def closure(self) -> list[str]:
        """Add the printed table up again. A margin that is not the sum of the
        cells it stands at the end of is a defect the gate cannot see."""
        bad = []
        if self.hidden:
            return bad                      # a cell printed as x or ? is the question
        if not self.margins:
            return bad
        for i, r in enumerate(self.cells):
            if sum(r) != self.row_total[i]:
                bad.append(f"row {self.row_labels[i]!r} holds {r} summing to "
                           f"{sum(r)}, but its printed total is {self.row_total[i]}")
        for j in range(self.nc):
            col = [self.cells[i][j] for i in range(self.nr)]
            if sum(col) != self.col_total[j]:
                bad.append(f"column {self.col_labels[j]!r} holds {col} summing to "
                           f"{sum(col)}, but its printed total is "
                           f"{self.col_total[j]}")
        if sum(self.row_total) != self.grand:
            bad.append(f"the row totals {self.row_total} sum to "
                       f"{sum(self.row_total)}, not to the printed grand total "
                       f"{self.grand}")
        if sum(self.col_total) != self.grand:
            bad.append(f"the column totals {self.col_total} sum to "
                       f"{sum(self.col_total)}, not to the printed grand total "
                       f"{self.grand}")
        return bad


class OneWay:
    """A frequency table: one label column, one count column, maybe a total."""

    def __init__(self, rows):
        body = rows[1:]
        self.total_row = body and body[-1][0].strip() == "Total"
        self.printed_total = cell_value(body[-1][1]) if self.total_row else None
        if self.total_row:
            body = body[:-1]
        self.labels = [r[0] for r in body]
        self.counts = [cell_value(r[1]) for r in body]

    def closure(self) -> list[str]:
        if self.total_row and sum(self.counts) != self.printed_total:
            return [f"the counts {self.counts} sum to {sum(self.counts)}, not to the "
                    f"printed total {self.printed_total}"]
        return []


# ---------------------------------------------------------------- options

NUM = re.compile(r"^\s*[−-]?\s*[\d,]+(?:\.\d+)?\s*%?\s*$")


def option_value(text: str):
    """A printed option as an exact rational, or None when it is words."""
    t = str(text).strip().replace(",", "").replace("−", "-")
    pct = t.endswith("%")
    t = t[:-1] if pct else t
    if "/" in t:
        a, b = t.split("/", 1)
        try:
            v = Q(a) / Q(b)
        except (ValueError, ZeroDivisionError):
            return None
    else:
        try:
            v = Q(t)
        except ValueError:
            return None
    return v / 100 if pct else v


def decimals(text: str) -> int:
    t = str(text).rstrip("%")
    return len(t.split(".")[1]) if "." in t else 0


def half_up(v: Q, step: Q) -> Q:
    k = v / step
    n = k.numerator // k.denominator
    return (n + 1 if (k - n) * 2 >= 1 else n) * step


# ------------------------------------------------------- reading the question

QMARK = re.compile(r"\s*\(Express your answer.*?\)\s*$", re.I)


def question(stem: str) -> str:
    """The sentence that asks, which is the last one on the page."""
    text = QMARK.sub("", stem.replace("\n", " ")).strip()
    parts = re.split(r"(?<=[.?])\s+(?=[A-Z])", text)
    return parts[-1].strip()


ASK = r"(?:what is the probability|which of the following is closest to the probability)"
FRAMES = [
    ("select_cond", re.compile(r"^If one of the (?P<cond>.+?) is selected at random, "
                               + ASK + r" that (?:the )?\S+ (?P<ev>.+)\?$", re.I)),
    ("given", re.compile(r"^.*?" + ASK + r" of selecting (?P<ev>.+?), given that "
                         r"(?:the )?\S+ (?P<cond>.+)\?$", re.I)),
    # the subject of the "If ..." clause is whatever the scenario calls its
    # units, from "the caller" to "a gas station customer selected at random on
    # that day", so the clause is taken whole and the labels found inside it
    ("if_cond", re.compile(r"^If (?P<cond>.+?), " + ASK
                           + r" that (?:the )?\S+ (?P<ev>.+)\?$", re.I)),
    ("of_the", re.compile(r"^Of the (?P<cond>.+?), what fraction (?P<ev>.+)\?$", re.I)),
    ("split_fraction", re.compile(r"^What fraction of the (?P<rest>.+)\?$", re.I)),
    ("split_percent", re.compile(r"^.*?what percent of (?P<rest>.+)\?$", re.I)),
    ("plain", re.compile(r"^.*?" + ASK + r" (?:that|of selecting) (?P<ev>.+)\?$",
                         re.I)),
]


class Unreadable(Exception):
    """The reader could not find the question on the page.

    Raised, never swallowed. A reader that quietly skips what it cannot parse
    reports "0 defects" in the same words as one that checked everything.
    """


def read_question(stem: str, rows: list[str], cols: list[str]):
    """(event rows, event cols, condition rows, condition cols), from the page."""
    qs = question(stem)
    why = []
    for name, pat in FRAMES:
        m = pat.match(qs)
        if not m:
            continue
        try:
            if name in ("split_fraction", "split_percent"):
                return split_two(m.group("rest"), rows, cols)
            ev, cond = m.group("ev"), m.groupdict().get("cond")
            e = sets_in(ev, rows, cols)
            c = sets_in(cond, rows, cols) if cond else ((), ())
            if e == ((), ()):
                raise Unreadable(f"{name}: no printed label is named in {ev!r}")
            if cond and c == ((), ()):
                raise Unreadable(f"{name}: no printed label is named in {cond!r}")
            if cond and _axis(e) is not None and _axis(e) == _axis(c):
                raise Unreadable(f"{name}: the event and the condition read as the "
                                 f"same axis")
            return e[0] or None, e[1] or None, c[0] or None, c[1] or None
        except Unreadable as exc:
            # the sentence fits this frame's punctuation but not its meaning --
            # "If one of these teens surveyed is selected at random" has the
            # shape of a condition and names no column. Keep looking; only a
            # page that fits no frame at all is unreadable.
            why.append(str(exc))
    raise Unreadable(f"no question frame reads {qs!r} ({'; '.join(why) or 'no match'})")


def _axis(pair):
    if pair[0] and not pair[1]:
        return "row"
    if pair[1] and not pair[0]:
        return "col"
    return None


JOIN = re.compile(r"\s+(?:and|but)\s+")


def sets_in(clause: str, rows: list[str], cols: list[str]):
    """The rows and the columns a clause names.

    A joint question names one of each, joined by "and" or "but", and the two
    halves leak into one another: "did not purchase gasoline and purchased a
    beverage" contains every token of the column "Beverage not purchased"
    although it says the opposite. So a conjunction is split first, and the
    split is accepted only when one half is purely a row and the other purely
    a column -- which is what a joint question is. A union written with "and"
    ("medium and heavy texters") fails that test and falls through to the
    whole clause, where it belongs.
    """
    for m in JOIN.finditer(clause):
        left, right = clause[:m.start()], clause[m.end():]
        lr, lc = match_labels(left, rows), match_labels(left, cols)
        rr, rc = match_labels(right, rows), match_labels(right, cols)
        if lr and not lc and rc and not rr:
            return lr, rc
        if lc and not lr and rr and not rc:
            return rr, lc
    return match_labels(clause, rows), match_labels(clause, cols)


def split_two(rest: str, rows: list[str], cols: list[str]):
    """"...states that have a state-level sales tax do not have a ... income tax"

    Two clauses run together with no punctuation between them, so every split
    point is tried and the one that names exactly one set on each axis wins.
    The first half is the condition: that is what "what fraction of X Y" means.

    The winner is the split that accounts for the *most printed label*, not
    the longest halves -- every split has the same words in it, so scoring by
    length picked whichever split came first and quietly halved a union.
    "soccer players and track athletes are returning" split after "players"
    reads as one row where the page names two.
    """
    toks = rest.split()
    best = None
    for k in range(1, len(toks)):
        left, right = " ".join(toks[:k]), " ".join(toks[k:])
        lr, lc = sets_in(left, rows, cols)
        rr, rc = sets_in(right, rows, cols)
        for cond, ev in (((lr, ()), ((), rc)), (((), lc), (rr, ()))):
            if not (cond[0] or cond[1]) or not (ev[0] or ev[1]):
                continue
            score = (_weight(cond[0], rows) + _weight(cond[1], cols)
                     + _weight(ev[0], rows) + _weight(ev[1], cols))
            if best is None or score > best[0]:
                best = (score, ev, cond)
    if best is None:
        raise Unreadable(f"cannot split {rest!r} into a condition and an event")
    _, ev, cond = best
    return ev[0] or None, ev[1] or None, cond[0] or None, cond[1] or None


def _weight(idx, labels) -> int:
    """How much printed label a match accounts for, counted in tokens."""
    return sum(len(label_tokens(labels[i])) for i in (idx or ()))


def meet(a, b):
    if a is None:
        return b
    if b is None:
        return a
    return tuple(i for i in a if i in b)


# ------------------------------------------------------------- the verdict

def judge(item, exact: Q, note="") -> list[str]:
    """Decide every printed option against the value the page gives."""
    bad = []
    if item.fmt == "spr":
        got = option_value(item.answer)
        if got is None:
            return [f"the grid-in answer {item.answer!r} is not a number"]
        if got != exact:
            bad.append(f"the page gives {exact} but the grid-in answer reads "
                       f"{item.answer!r} ({got})")
        if len(item.answer) > GRID_CHARS:
            bad.append(f"the grid-in answer {item.answer!r} needs "
                       f"{len(item.answer)} characters, more than the {GRID_CHARS} "
                       f"the field holds")
        return bad

    vals = [option_value(c) for c in item.choices]
    if any(v is None for v in vals):
        return [f"an option is not a number: {item.choices}"]
    if len(set(vals)) != 4:
        bad.append(f"two options have the same value: {item.choices}")
    ki = LETTERS.index(item.answer)

    if re.search(r"\bclosest\b|\bapproximately\b|\bnearest\b", item.stem, re.I) \
            and "%" not in item.choices[ki]:
        gaps = [abs(v - exact) for v in vals]
        best = min(gaps)
        near = [i for i, g in enumerate(gaps) if g == best]
        if len(near) != 1:
            bad.append(f"options {[item.choices[i] for i in near]} are equally close "
                       f"to the exact value {exact}, so the page has no single "
                       f"closest answer")
        elif near[0] != ki:
            bad.append(f"the exact value {exact} is closest to "
                       f"{item.choices[near[0]]!r}, but {item.choices[ki]!r} is keyed")
        return bad

    kt = item.choices[ki]
    if "%" in kt:
        step = Q(1, 10 ** decimals(kt))
        scaled = exact * 100
        if (scaled / step - (scaled / step).numerator // (scaled / step).denominator) \
                * 2 == 1:
            bad.append(f"{scaled}% sits exactly halfway between two printable "
                       f"percents, so which is nearest is a convention")
        target = half_up(scaled, step) / 100
    elif "." in kt:
        target = exact                      # an exact decimal; the stem promised one
    else:
        target = exact

    right = [i for i, v in enumerate(vals) if v == target]
    if len(right) != 1:
        bad.append(f"{len(right)} of the four options equal {target} "
                   f"({[item.choices[i] for i in right]}) in {item.choices}{note}")
    elif right[0] != ki:
        bad.append(f"the page gives {target}, printed as "
                   f"{item.choices[right[0]]!r}, but {item.choices[ki]!r} is keyed")
    return bad


# ------------------------------------------------------------- the families

def check_two_way(item) -> list[str]:
    T = Printed(item.table)
    bad = T.closure()
    er, ec, cr, cc = read_question(item.stem, T.row_labels, T.col_labels)
    den = T.count(cr, cc)
    if den == 0:
        return bad + ["the condition the stem names covers no cells"]
    exact = Q(T.count(meet(er, cr), meet(ec, cc)), den)
    return bad + judge(item, exact)


def check_freq_table(item) -> list[str]:
    F = OneWay(item.table)
    bad = F.closure()
    hit = match_labels(question(item.stem), F.labels)
    if len(hit) != 1:
        raise Unreadable(f"the question names {len(hit)} of the printed categories")
    return bad + judge(item, Q(F.counts[hit[0]], sum(F.counts)))


def check_freq_grouped(item) -> list[str]:
    F = OneWay(item.table)
    bad = F.closure()
    qs = question(item.stem)
    spans = []
    for m in re.finditer(r"at least (\d[\d,]*)|scored at least (\d[\d,]*)", qs, re.I):
        spans.append(float((m.group(1) or m.group(2)).replace(",", "")))
    if len(spans) != 2:
        raise Unreadable(f"expected two cuts in {qs!r}, found {spans}")
    lo, hi = spans
    inside = [F.counts[i] for i, lab in enumerate(F.labels)
              if (s := label_span(lab)) and s[0] >= lo]
    above = [F.counts[i] for i, lab in enumerate(F.labels)
             if (s := label_span(lab)) and s[0] >= hi]
    if not inside:
        raise Unreadable("no printed interval falls inside the condition")
    return bad + judge(item, Q(sum(above), sum(inside)))


LIST_SPLIT = re.compile(r",\s*and\s+|\s+and\s+|,\s*")


def check_bag(item) -> list[str]:
    head = item.stem.split(". ")[0]
    body = head.split(":", 1)[1] if ":" in head else \
        re.sub(r"^.*?(?:contains|there are)\s+", "", head, flags=re.I)
    pairs = []
    for part in LIST_SPLIT.split(body.rstrip(".")):
        m = re.match(r"^\s*(\d[\d,]*)\s+([A-Za-z]+)", part)
        if m:
            pairs.append((int(m.group(1).replace(",", "")), m.group(2).lower()))
    if len(pairs) < 2:
        raise Unreadable(f"cannot read the counts out of {head!r}")
    total = sum(k for k, _ in pairs)
    qs = question(item.stem)
    m = re.search(r"neither (\w+) nor (\w+)", qs, re.I)
    if m:
        out = {m.group(1).lower(), m.group(2).lower()}
        if not out <= {c for _, c in pairs}:
            raise Unreadable(f"the excluded colours {out} are not in the list")
        num = sum(k for k, c in pairs if c not in out)
    else:
        named = [k for k, c in pairs if re.search(rf"\b{c}\b", qs, re.I)]
        if len(named) != 1:
            raise Unreadable(f"the question names {len(named)} of the listed kinds")
        num = named[0]
    return judge(item, Q(num, total))


def check_subset(item) -> list[str]:
    head = item.stem.split(". ")[0]
    nums = [int(t.replace(",", "")) for t in re.findall(r"\b(\d[\d,]*)\b", head)]
    if re.search(r"\bpolygon\b", head, re.I):
        if not nums:
            raise Unreadable("no side count in the polygon stem")
        return judge(item, Q(1, nums[0]))
    big = [v for v in nums if v == max(nums)]
    small = [v for v in nums if v != max(nums)]
    if not big or not small:
        raise Unreadable(f"cannot read a part and a whole out of {head!r}")
    return judge(item, Q(small[0], max(nums)))


def check_data_set(item) -> list[str]:
    first = item.stem.split("\n")[0]
    vals = [int(t.replace(",", "").replace("−", "-"))
            for t in re.findall(r"−?-?\d[\d,]*", first)]
    if len(vals) < 3:
        raise Unreadable(f"cannot read a data set out of {first!r}")
    qs = question(item.stem)
    tests = {"negative": lambda v: v < 0, "positive": lambda v: v > 0,
             "even": lambda v: v % 2 == 0, "odd": lambda v: v % 2 != 0}
    named = [t for t in tests if re.search(rf"\b{t}\b", qs, re.I)]
    if len(named) != 1:
        raise Unreadable(f"the question names {named} traits")
    return judge(item, Q(sum(1 for v in vals if tests[named[0]](v)), len(vals)))


def check_count(item) -> list[str]:
    stem = item.stem
    probs = [Q(t) for t in re.findall(r"\b(0\.\d+)\b", stem)]
    if not probs:
        raise Unreadable("no probability printed in the stem")
    if re.search(r"nearest integer", stem, re.I):
        m = re.search(r"increased to ([\d,]+)", stem)
        if not m:
            raise Unreadable("no total printed for the rounding question")
        n = int(m.group(1).replace(",", ""))
        exact = probs[0] * n
        if (exact - exact.numerator // exact.denominator) * 2 == 1:
            return [f"{exact} sits exactly halfway between two integers"]
        return judge(item, half_up(exact, Q(1)))
    m = re.search(r"total of ([\d,]+)|contains a total of ([\d,]+)|has ([\d,]+)|"
                  r"holds ([\d,]+)", stem)
    if not m:
        raise Unreadable("no total printed in the stem")
    n = int(next(g for g in m.groups() if g).replace(",", ""))
    if len(probs) == 2:
        return judge(item, (1 - probs[0] - probs[1]) * n)
    return judge(item, probs[0] * n)


def check_symbolic(item) -> list[str]:
    m = re.match(r"There are n ([\w\- ]+?) and ([\d,]+) ([\w\- ]+?) "
                 r"(?:on|in) an? ", item.stem)
    if not m:
        raise Unreadable(f"cannot read the two groups out of {item.stem[:60]!r}")
    first, k, second = m.group(1), int(m.group(2).replace(",", "")), m.group(3)
    qs = question(item.stem)
    mm = re.search(r"of selecting a ([\w\- ]+?) ", qs)
    if not mm:
        raise Unreadable(f"cannot read which group is asked for in {qs!r}")
    asked = mm.group(1).strip()
    if words(asked) <= words(first):
        top = lambda n: n
    elif words(asked) <= words(second):
        top = lambda n: k
    else:
        raise Unreadable(f"{asked!r} names neither group")

    def value(text, n):
        """An option in n as an exact rational at a given n.

        The two sides of the bar are evaluated separately in integers and the
        fraction built from them: `eval` on the whole string would divide in
        floating point, and 7/36 would never equal Fraction(7, 36).
        """
        t = text.replace("\u2212", "-").replace(",", "")
        if t.count("/") != 1 or not re.fullmatch(r"[0-9n+() /]+", t):
            return None
        top, bot = t.split("/")
        try:
            a, b = (int(eval(x.replace("n", f"({n})"), {"__builtins__": {}}, {}))
                    for x in (top, bot))
        except Exception:                                           # noqa: BLE001
            return None
        return None if b == 0 else Q(a, b)

    right = []
    for i, ch in enumerate(item.choices):
        if all((v := value(ch, n)) is not None and v == Q(top(n), n + k)
               for n in (7, 13, 29)):
            right.append(i)
    if len(right) != 1:
        return [f"{len(right)} of the four options equal the probability in n: "
                f"{item.choices}"]
    if right[0] != LETTERS.index(item.answer):
        return [f"the correct option is {item.choices[right[0]]!r} but "
                f"{item.choices[LETTERS.index(item.answer)]!r} is keyed"]
    return []


def check_rate(item) -> list[str]:
    m = re.match(r"If ([\d,]+) .*?\bfirst ([\d,]+) .*?\bfirst (\d+) days\?",
                 item.stem)
    if not m:
        raise Unreadable(f"cannot read the rate, target and span out of "
                         f"{item.stem[:80]!r}")
    rate, total, days = (int(g.replace(",", "")) for g in m.groups())
    return judge(item, Q(rate * days, total))


def check_missing_cell(item) -> list[str]:
    T = Printed(item.table)
    bad = T.closure()
    if len(T.hidden) != 1:
        raise Unreadable(f"{len(T.hidden)} cells are printed as unknown")
    hr, hc = T.hidden[0]
    qs = question(item.stem)
    said = [s for s in re.split(r"(?<=[.?])\s+(?=[A-Z])",
                                QMARK.sub("", item.stem)) if "probability" in s]
    if not said:
        raise Unreadable("no stated probability on the page")
    sent = said[-1]
    m = re.search(r"If one of the (.+?) is chosen at random", sent)
    if not m:
        raise Unreadable(f"cannot find the condition in {sent!r}")
    rows = match_labels(m.group(1), T.row_labels)
    m2 = re.search(r"the probability that (.+?) is ([\d,]+)/([\d,]+)", sent)
    if not m2:
        raise Unreadable(f"cannot find the stated probability in {sent!r}")
    cols = match_labels(m2.group(1), T.col_labels)
    p = Q(int(m2.group(2)), int(m2.group(3)))
    if len(rows) != 1 or len(cols) != 1:
        raise Unreadable(f"the stem names {len(rows)} rows and {len(cols)} columns")
    if rows[0] != hr:
        raise Unreadable("the stated probability is about a row with no unknown")
    known = [v for j, v in enumerate(T.cells[hr]) if j != hc]
    top = T.cells[hr][cols[0]]
    if top is None:
        return bad + ["the stated probability is about the hidden cell itself"]
    if p == 0:
        return bad + ["a stated probability of zero determines nothing"]
    total = Q(top) / p
    x = total - sum(known)
    if x.denominator != 1:
        return bad + [f"the stated probability {p} gives a non-integer cell {x}"]
    if not qs.startswith("What is the value of x"):
        raise Unreadable(f"unexpected question {qs!r}")
    return bad + judge(item, Q(x))


def check_cell_from_total(item) -> list[str]:
    T = Printed(item.table)
    bad = T.closure()
    if len(T.hidden) != 1:
        raise Unreadable(f"{len(T.hidden)} cells are printed as unknown")
    printed = sum(v for r in T.cells for v in r if v is not None)
    prose = QMARK.sub("", item.stem)[:-len(question(item.stem))]
    bigger = {int(t.replace(",", "")) for t in re.findall(r"\b(\d[\d,]*)\b", prose)
              if int(t.replace(",", "")) > printed}
    if len(bigger) != 1:
        raise Unreadable(f"the scenario prose names {sorted(bigger)} as possible "
                         f"grand totals; exactly one is needed")
    n = bigger.pop()
    qs = question(item.stem)
    m = re.match(r"^How many of the (?P<rest>.+)\?$", qs, re.I)
    if not m:
        raise Unreadable(f"unexpected question {qs!r}")
    # "the seedlings that did not flower were grown under a lamp" is a column
    # clause and a row clause run together, and the "not" in the first half
    # reaches the row label in the second. Split it the way the percent frame
    # is split, and take whichever half names each axis on its own.
    er, ec, cr, cc = split_two(m.group("rest"), T.row_labels, T.col_labels)
    rows = tuple(sorted(set((er or ()) + (cr or ()))))
    cols = tuple(sorted(set((ec or ()) + (cc or ()))))
    hr, hc = T.hidden[0]
    if rows != (hr,) or cols != (hc,):
        raise Unreadable(f"the question names rows {rows} and columns {cols}, but "
                         f"the unknown cell is at {(hr, hc)}")
    return bad + judge(item, Q(n - printed))


MULTS = {"twice": 2, "three times": 3, "four times": 4}


def check_percent_columns(item) -> list[str]:
    rows = item.table
    labels = [r[0] for r in rows[1:-1]]
    cols = rows[0][1:]
    pct = [[Q(str(v).rstrip("%")) for v in r[1:]] for r in rows[1:-1]]
    bad = []
    for j, lab in enumerate(cols):
        s = sum(r[j] for r in pct)
        if s != 100:
            bad.append(f"the {lab} column of percentages totals {s}%, not 100%")
    m = re.search(r"the number of ([\w\- ]+?) (?:responses|answers) was "
                  r"(twice|three times|four times) the number of "
                  r"([\w\- ]+?) (?:responses|answers)", item.stem)
    if not m:
        raise Unreadable("the ratio between the two columns is not printed")
    bigger, mult = m.group(1), MULTS[m.group(2)]
    big = [j for j, lab in enumerate(cols) if words(lab) <= words(bigger)]
    if len(big) != 1:
        raise Unreadable(f"{bigger!r} names {len(big)} of the printed columns")
    qs = question(item.stem)
    mm = re.search(r"preferred (?:a )?(.+?) is selected at random", qs)
    if not mm:
        raise Unreadable(f"cannot find the conditioning row in {qs!r}")
    hit = [i for i, lab in enumerate(labels) if words(lab) <= words(mm.group(1))]
    if len(hit) != 1:
        raise Unreadable(f"the question names {len(hit)} rows")
    tail = qs.split("probability that", 1)[-1]
    asked = [j for j, lab in enumerate(cols) if words(lab) <= words(tail)]
    if len(asked) != 1:
        raise Unreadable(f"the question names {len(asked)} columns")
    w = [mult if j == big[0] else 1 for j in range(len(cols))]
    parts = [pct[hit[0]][j] * w[j] for j in range(len(cols))]
    if sum(parts) == 0:
        return bad + ["nobody chose this row, so the condition is empty"]
    return bad + judge(item, parts[asked[0]] / sum(parts))


FRAC_WORDS = {"one half": Q(1, 2), "one third": Q(1, 3), "one fourth": Q(1, 4),
              "two thirds": Q(2, 3), "one fifth": Q(1, 5),
              "three fourths": Q(3, 4)}


def check_nearest_row(item) -> list[str]:
    T = Printed(item.table)
    bad = T.closure()
    qs = question(item.stem)
    frac = [v for k, v in FRAC_WORDS.items() if k in qs.lower()]
    if len(frac) != 1:
        raise Unreadable(f"the question names {len(frac)} fractions")
    cols = match_labels(qs, T.col_labels)
    if len(cols) != 1:
        raise Unreadable(f"the question names {len(cols)} columns")
    j = cols[0]
    colv = [T.cells[i][j] for i in range(T.nr)]
    target = frac[0] * sum(colv)
    gaps = [abs(Q(v) - target) for v in colv]
    best = min(gaps)
    near = [i for i, g in enumerate(gaps) if g == best]
    if len(near) != 1:
        bad.append(f"rows {[T.row_labels[i] for i in near]} are equally close to "
                   f"{target}, so there is no single nearest row")
        return bad
    want = T.row_labels[near[0]]
    if sorted(item.choices) != sorted(T.row_labels):
        bad.append(f"the options {item.choices} are not the table's rows "
                   f"{T.row_labels}")
    keyed = item.choices[LETTERS.index(item.answer)]
    if keyed != want:
        bad.append(f"{want!r} is nearest to {target} but {keyed!r} is keyed")
    return bad


# ------------------------------------------------------- wave m1 siblings
#
# The _alt templates ask their parents' questions in new situations and new
# sentence frames, so the parents' readers, which match the parents' wording,
# do not all fit. These read the same things from the page in a way that does
# not depend on the frame: the condition is whatever comes before the asking
# phrase, the event whatever comes after it.

ASK_AT = re.compile(r"\bwhat fraction\b|\bwhat is the probability\b", re.I)
AT_LEAST = re.compile(r"\bat least (\d[\d,]*)", re.I)


ASK_CLOSE = re.compile(r"\bwhich of the following is closest to the "
                       r"(?:fraction|probability)\b", re.I)


def check_freq_grouped_alt(item, ask=ASK_AT) -> list[str]:
    """Of those at least a (the clause before the ask), what share are at
    least b (the clause after it)? Counted off the printed intervals. `ask`
    is the asking phrase that splits the two (a "closest to" page has its own)."""
    F = OneWay(item.table)
    bad = F.closure()
    text = QMARK.sub("", item.stem.replace("\n", " ")).strip()
    asks = list(ask.finditer(text))
    if len(asks) != 1:
        raise Unreadable(f"expected one asking phrase, found {len(asks)}")
    before, after = text[:asks[0].start()], text[asks[0].end():]
    cond, ev = AT_LEAST.findall(before), AT_LEAST.findall(after)
    if not cond or len(ev) != 1:
        raise Unreadable(f"cannot find the condition {cond} and the event {ev}")
    lo, hi = (float(cond[-1].replace(",", "")), float(ev[0].replace(",", "")))
    spans = [label_span(lab) for lab in F.labels]
    if any(t is None for t in spans):
        raise Unreadable(f"a printed label is not an interval: {F.labels}")
    starts = [t[0] for t in spans]
    for cut in (lo, hi):
        if cut not in starts:
            bad.append(f"the cut {cut:g} falls inside a printed interval, so the "
                       f"table cannot say which units lie above it")
    inside = [k for k, t in zip(F.counts, spans) if t[0] >= lo]
    above = [k for k, t in zip(F.counts, spans) if t[0] >= hi]
    if not inside or sum(inside) == 0:
        raise Unreadable("no printed interval falls inside the condition")
    return bad + judge(item, Q(sum(above), sum(inside)))


AS_MANY = re.compile(r"^\s*as many\b", re.I)


def ratio_columns(stem: str, cols: list[str]):
    """(bigger column, multiplier) from the sentence that compares the groups.

    Two shapes are read. "B has three times as many X as A" and "three times
    as many X at B as at A": the bigger group is named before the second
    "as". "The number at B was three times the number at A": the bigger is
    named before the multiplier. Either way both columns must be named, one
    on each side, or the sentence is not read at all.
    """
    for sent in re.split(r"(?<=[.?])\s+", stem):
        m = re.search(r"\b(twice|three times|four times)\b", sent, re.I)
        if not m:
            continue
        left, right = sent[:m.start()], sent[m.end():]
        if AS_MANY.match(right):
            rest = AS_MANY.sub("", right)
            k = rest.find(" as ")
            if k < 0:
                raise Unreadable(f"'as many' with no second 'as' in {sent!r}")
            big_t, small_t = left + " " + rest[:k], rest[k + 4:]
        else:
            big_t, small_t = left, right
        big, small = match_labels(big_t, cols), match_labels(small_t, cols)
        if len(big) != 1 or len(small) != 1 or big == small:
            raise Unreadable(f"{sent!r} names columns {big} and {small}")
        return big[0], MULTS[m.group(1).lower()]
    raise Unreadable("the ratio between the two columns is not printed")


def check_percent_columns_alt(item) -> list[str]:
    rows = item.table
    labels = [r[0] for r in rows[1:-1]]
    cols = rows[0][1:]
    pct = [[Q(str(v).rstrip("%")) for v in r[1:]] for r in rows[1:-1]]
    bad = []
    for j, lab in enumerate(cols):
        total = sum(r[j] for r in pct)
        if total != 100:
            bad.append(f"the {lab} column of percentages totals {total}%, not 100%")
    big, mult = ratio_columns(QMARK.sub("", item.stem), cols)
    qs = question(item.stem)
    m = ASK_AT.search(qs)
    if not m:
        raise Unreadable(f"no asking phrase in {qs!r}")
    hit = match_labels(qs[:m.start()], labels)
    asked = match_labels(qs[m.end():], cols)
    if len(hit) != 1 or len(asked) != 1:
        raise Unreadable(f"the question names rows {hit} and columns {asked}")
    w = [mult if j == big else 1 for j in range(len(cols))]
    parts = [pct[hit[0]][j] * w[j] for j in range(len(cols))]
    if sum(parts) == 0:
        return bad + ["nobody is in this row, so the condition is empty"]
    return bad + judge(item, parts[asked[0]] / sum(parts))



# ------------------------------------------------------------ wave m2 kinds

def _sentences(stem: str) -> list[str]:
    return re.split(r"(?<=[.?])\s+(?=[A-Z])", QMARK.sub("", stem.replace("\n", " ")).strip())


def check_fill_then(item) -> list[str]:
    """One cell is a question mark and the prose states the grand total: fill
    the cell from the total, then read the conditional as for any table."""
    T = Printed(item.table)
    if len(T.hidden) != 1:
        raise Unreadable(f"{len(T.hidden)} cells are printed as unknown")
    printed = T.total()
    prose = " ".join(_sentences(item.stem)[:-1])
    bigger = {int(t.replace(",", "")) for t in re.findall(r"\b(\d[\d,]*)\b", prose)
              if int(t.replace(",", "")) > printed}
    if len(bigger) != 1:
        raise Unreadable(f"the prose names {sorted(bigger)} as possible grand totals")
    x = bigger.pop() - printed
    hr, hc = T.hidden[0]
    if x < 1:
        return [f"the stated total leaves {x} for the missing cell"]
    T.cells[hr][hc] = x
    T.hidden = []
    er, ec, cr, cc = read_question(item.stem, T.row_labels, T.col_labels)
    bad = []
    if not ((cr is None or hr in cr) and (cc is None or hc in cc)):
        bad.append("the missing cell lies outside the condition, so the question "
                   "never needs it")
    den = T.count(cr, cc)
    if den == 0:
        return bad + ["the condition the stem names covers no cells"]
    return bad + judge(item, Q(T.count(meet(er, cr), meet(ec, cc)), den))


REV_SAID = [re.compile(r"one of the (?P<g>.+?)(?: is selected at random|, chosen at "
                       r"random),? .*?is (?P<p>0\.\d+|\d+/\d+)\.$"),
            re.compile(r"^Of the (?P<g>.+?), (?P<pct>\d+(?:\.\d+)?)% also ")]
REV_ASK = [re.compile(r"one of the (?P<g>.+?) (?:is selected|will be chosen) at random",
                      re.I),
           re.compile(r"What fraction of the (?P<g>.+?) also ")]


def check_reverse(item) -> list[str]:
    """Two group sizes and P(second | first) are printed; the answer is
    P(first | second). Each group's size is the number printed right before
    the group's own name, found by that name as the stem uses it."""
    sents = _sentences(item.stem)
    for i, sent in enumerate(sents):
        m = next((r.search(sent) for r in REV_SAID if r.search(sent)), None)
        if m:
            break
    else:
        raise Unreadable("no stated probability on the page")
    g_said = m.group("g")
    p = Q(m.group("p")) if m.groupdict().get("p") else Q(m.group("pct")) / 100
    rest = " ".join(sents[i + 1:])
    a = next((r.search(rest) for r in REV_ASK if r.search(rest)), None)
    if not a:
        raise Unreadable(f"cannot find the group the question is about in {rest!r}")
    g_ask = a.group("g")
    if g_ask == g_said:
        return ["the question conditions on the same group the stem already did"]
    intro = " ".join(sents[:i])

    def size(g):
        hit = re.findall(r"([\d,]+) " + re.escape(g) + r"\b", intro)
        if len(hit) != 1:
            raise Unreadable(f"{len(hit)} counts printed before {g!r}")
        return int(hit[0].replace(",", ""))

    n_said, n_ask = size(g_said), size(g_ask)
    both = p * n_said
    if both.denominator != 1:
        return [f"{p} of {n_said} is not a whole number of people in both groups"]
    if both > n_ask:
        return [f"the overlap {both} is larger than the {n_ask} in the second group"]
    return judge(item, both / n_ask)


def check_count_hard1(item) -> list[str]:
    """Two totals and a probability; the probability is about the total the
    stem says the number changed to (or the second one printed)."""
    stem = item.stem
    tot = [int(t.replace(",", "")) for t in
           re.findall(r"\b([\d,]+) (?:million|thousand)\b", stem)]
    if len(tot) != 2:
        raise Unreadable(f"expected two totals, found {tot}")
    m = re.search(r"(?:increased|decreased) to ([\d,]+)", stem)
    n = int(m.group(1).replace(",", "")) if m else tot[1]
    pm = re.search(r"\bis (0\.\d+)\.", stem)
    if not pm:
        raise Unreadable("no probability printed in the stem")
    exact = Q(pm.group(1)) * n
    if (exact - exact.numerator // exact.denominator) * 2 == 1:
        return [f"{exact} sits exactly halfway between two whole numbers"]
    if re.search(r"closest to", stem) and item.fmt == "mcq":
        return judge(item, exact)
    if not re.search(r"nearest whole number", stem):
        raise Unreadable("the stem does not say how to round")
    target = half_up(exact, Q(1))
    if item.fmt == "spr":
        return judge(item, target)
    # "to the nearest whole number" asks for one value, not the nearest of four
    # options; `judge` reads any "nearest" as the latter, so decide it here
    vals = [option_value(c) for c in item.choices]
    right = [i for i, v in enumerate(vals) if v == target]
    if len(right) != 1:
        return [f"{len(right)} of the four options equal {target} in {item.choices}"]
    if right[0] != LETTERS.index(item.answer):
        return [f"{item.choices[right[0]]!r} is {target} but "
                f"{item.choices[LETTERS.index(item.answer)]!r} is keyed"]
    return []


EVENT_SAID = [
    re.compile(r"If one of the (?P<cond>.+?) is chosen at random, the probability that "
               r"(?P<ev>.+?) is (?P<p>\d+/\d+|0\.\d+)\."),
    re.compile(r"Of the (?P<cond>.+?), exactly (?P<pct>\d+(?:\.\d+)?)% (?P<ev>.+?)\."),
    re.compile(r"probability of selecting (?P<ev>.+?), given that (?P<cond>.+?), is "
               r"(?P<p>\d+/\d+|0\.\d+)\."),
]


def check_missing_event(item) -> list[str]:
    """A stated conditional probability and one cell printed as x, which may
    sit inside the event: p(S + x) = s + e x, solved for x from the page."""
    T = Printed(item.table)
    if len(T.hidden) != 1:
        raise Unreadable(f"{len(T.hidden)} cells are printed as unknown")
    m = next((r.search(item.stem) for r in EVENT_SAID if r.search(item.stem)), None)
    if not m:
        raise Unreadable("no stated probability on the page")
    p = Q(m.group("p")) if m.groupdict().get("p") else Q(m.group("pct")) / 100
    cr, cc = match_labels(m.group("cond"), T.row_labels), match_labels(m.group("cond"),
                                                                        T.col_labels)
    er, ec = match_labels(m.group("ev"), T.row_labels), match_labels(m.group("ev"),
                                                                      T.col_labels)
    if bool(cr) == bool(cc) or bool(er) == bool(ec) or bool(cr) == bool(er):
        raise Unreadable(f"the condition reads as rows {cr} cols {cc} and the event "
                         f"as rows {er} cols {ec}")
    grp = [(i, j) for i in range(T.nr) for j in range(T.nc)
           if (not cr or i in cr) and (not cc or j in cc)]
    evc = [(i, j) for (i, j) in grp if (not er or i in er) and (not ec or j in ec)]
    hid = T.hidden[0]
    if hid not in grp:
        return ["the unknown cell is outside the group the stated probability is about"]
    S = sum(T.cells[i][j] for i, j in grp if (i, j) != hid)
    s_ = sum(T.cells[i][j] for i, j in evc if (i, j) != hid)
    e = 1 if hid in evc else 0
    if p == e:
        return ["the stated probability does not determine x"]
    x = (s_ - p * S) / (p - e)
    if x.denominator != 1 or x < 1:
        return [f"the stated probability gives x = {x}, not a positive whole number"]
    if not question(item.stem).startswith("What is the value of x"):
        raise Unreadable(f"unexpected question {question(item.stem)!r}")
    return judge(item, x)

READERS = {
    "prob.two_way.marginal": check_two_way,
    "prob.two_way.joint": check_two_way,
    "prob.two_way.conditional": check_two_way,
    "prob.two_way.grouped": check_two_way,
    "prob.two_way.missing_cell": check_missing_cell,
    "prob.two_way.cell_from_total": check_cell_from_total,
    "prob.two_way.percent_columns": check_percent_columns,
    "prob.two_way.nearest_row": check_nearest_row,
    "prob.freq_table": check_freq_table,
    "prob.freq_grouped": check_freq_grouped,
    "prob.bag": check_bag,
    "prob.subset": check_subset,
    "prob.data_set": check_data_set,
    "prob.count_from_prob": check_count,
    "prob.symbolic": check_symbolic,
    "prob.rate_share": check_rate,
    "prob.freq_grouped_alt1": check_freq_grouped_alt,
    "prob.freq_grouped_alt2": check_freq_grouped_alt,
    # the parent's reader already reads only the fraction words and the one
    # column label in the question, which is all the siblings change
    "prob.two_way.nearest_row_alt1": check_nearest_row,
    "prob.two_way.nearest_row_alt2": check_nearest_row,
    "prob.two_way.percent_columns_alt1": check_percent_columns_alt,
    "prob.two_way.percent_columns_alt2": check_percent_columns_alt,
    # the parents' readers read these from the page as they stand
    "prob.two_way.marginal_alt1": check_two_way,
    "prob.three_groups": check_count,
    # wave m2 hard kinds
    "prob.two_way.conditional_hard1": check_two_way,
    "prob.two_way.fill_then_conditional": check_fill_then,
    "prob.reverse_conditional": check_reverse,
    "prob.count_from_prob_hard1": check_count_hard1,
    "prob.two_way.missing_event_cell": check_missing_event,
    # task 5 (2026-12-07) corrected siblings: the parents' pages, other wrong options
    "prob.subset_alt1": check_subset,
    "prob.data_set_alt1": check_data_set,
    "prob.freq_grouped_alt3": check_freq_grouped,
    "prob.freq_grouped_alt4": check_freq_grouped_alt,
    "prob.freq_grouped_hard1": lambda it: check_freq_grouped_alt(it, ASK_CLOSE),
    "prob.two_way.cell_from_total_alt1": check_cell_from_total,
    "prob.two_way.joint_alt1": check_two_way,
    # task 3 (2026-12-07): the parents' pages, never on a real-world table
    "prob.two_way.marginal_alt2": check_two_way,
    "prob.two_way.conditional_alt1": check_two_way,
    "prob.two_way.missing_cell_alt1": check_missing_cell,
}



# ---- task 3 group T5 scenario siblings (families/scenario.py)
#
# The situation comes from a scenario case, so these readers never look for a situation's own words: they read
# the cuts or the round the question names, the trait the intro sentence names ("sorted by whether they ...
# (Yes) or not (No)"), and recount the printed table.

ASK_T5 = r"(?:what is the probability|which of the following is closest to the probability)"
LEAD_T5 = r"(?:To the nearest [a-z ]+, what percent|What fraction)"


def check_grouped_alt5(item) -> list[str]:
    """Of those at least a, what fraction are at least b: the cuts may print as money ("at least $1,250")."""
    F = OneWay(item.table)
    bad = F.closure()
    qs = question(item.stem)
    spans = [float(m.group(1).replace(",", "")) for m in re.finditer(r"at least \$?(\d[\d,]*)", qs)]
    if len(spans) != 2:
        raise Unreadable(f"expected two cuts in {qs!r}, found {spans}")
    lo, hi = spans
    if lo >= hi:
        return bad + [f"the condition's cut {lo} is not below the event's cut {hi}"]
    starts = [s[0] for lab in F.labels if (s := label_span(lab))]
    if lo not in starts or hi not in starts:
        return bad + [f"a cut ({lo} or {hi}) is not the start of a printed interval"]
    inside = [F.counts[i] for i, lab in enumerate(F.labels) if (s := label_span(lab)) and s[0] >= lo]
    above = [F.counts[i] for i, lab in enumerate(F.labels) if (s := label_span(lab)) and s[0] >= hi]
    return bad + judge(item, Q(sum(above), sum(inside)))


T5_FRAMES = [   # (pattern, what it asks): "joint", "yes_given_round", "round_given_yes"
    (re.compile(r"^" + LEAD_T5 + r" of the ([\d,]+) .+? were chosen in round (\d) and (.+)\?$"), "joint"),
    (re.compile(r"^If one of the ([\d,]+) .+? is selected at random, what is the probability that the "
                r"selected .+? is one of the round (\d) .+? that (.+)\?$"), "joint"),
    (re.compile(r"^" + LEAD_T5 + r" of the .+? chosen in round (\d) (.+)\?$"), "yes_given_round"),
    (re.compile(r"^If one of the .+? chosen in round (\d) is selected at random, " + ASK_T5
                + r" that the selected .+? is one of those that (.+)\?$"), "yes_given_round"),
    (re.compile(r"^Of the .+? that (.+), what fraction were chosen in round (\d)\?$"), "round_given_yes"),
    (re.compile(r"^To the nearest [a-z ]+, what percent of the .+? that (.+) were chosen in round (\d)\?$"),
     "round_given_yes"),
    (re.compile(r"^If one of the .+? that (.+) is selected at random, " + ASK_T5
                + r" that the selected .+? was chosen in round (\d)\?$"), "round_given_yes"),
]


def check_survey_two_way(item) -> list[str]:
    T = Printed(item.table)
    bad = T.closure()
    m = re.search(r"sorted by whether they (.+?) \(Yes\) or not \(No\)\.", item.stem)
    if not m:
        raise Unreadable("the intro does not say what the Yes and No rows count")
    trait = m.group(1)
    if T.row_labels != ["Yes", "No"]:
        raise Unreadable(f"rows {T.row_labels}")
    qs = question(item.stem)
    for pat, what in T5_FRAMES:
        q = pat.match(qs)
        if not q:
            continue
        g = q.groups()
        if what == "joint":
            n, rnd, tr = int(g[0].replace(",", "")), g[1], g[2]
            if n != T.total():
                return bad + [f"the question counts {n} members but the table holds {T.total()}"]
        elif what == "yes_given_round":
            rnd, tr = g
        else:
            tr, rnd = g
        if tr != trait:
            continue                      # this frame's split put words of the question into the trait
        lab = f"Round {rnd}"
        if lab not in T.col_labels:
            return bad + [f"the question names {lab}, which the table does not print"]
        j = T.col_labels.index(lab)
        cell = T.cells[0][j]
        den = {"joint": T.total(), "yes_given_round": T.count(None, [j]),
               "round_given_yes": T.count([0], None)}[what]
        return bad + judge(item, Q(cell, den))
    raise Unreadable(f"no T5 frame reads {qs!r}")


def check_survey_cell(item) -> list[str]:
    """One Yes cell is '?': the sample size the setup states, less the printed cells. The sample is the
    smallest number the intro prints that is larger than the printed cells' sum (the population is larger
    still)."""
    T = Printed(item.table)
    if T.row_labels != ["Yes", "No"] or len(T.hidden) != 1 or T.hidden[0][0] != 0:
        raise Unreadable("expected one hidden cell in the Yes row")
    m = re.search(r"sorted by whether they (.+?) \(Yes\) or not \(No\)\.", item.stem)
    if not m:
        raise Unreadable("the intro does not say what the Yes and No rows count")
    q = re.match(r"^How many of the .+? chosen in round (\d) (.+)\?$", question(item.stem))
    if not q or q.group(2) != m.group(1):
        raise Unreadable(f"question {question(item.stem)!r}")
    if T.col_labels.index(f"Round {q.group(1)}") != T.hidden[0][1]:
        return [f"the question asks about Round {q.group(1)}, but the hidden cell is elsewhere"]
    shown = T.total()
    intro = item.stem[:m.start()]
    nums = [int(t.replace(",", "")) for t in re.findall(r"\b\d[\d,]*\b", intro)]
    big = [v for v in nums if v > shown]
    if not big:
        raise Unreadable("no stated sample size exceeds the printed cells")
    return judge(item, Q(min(big) - shown))


def check_survey_count(item) -> list[str]:
    """'If one of the N ... is selected at random, the probability that ... is p. How many of the N ...?'"""
    m = re.search(r"If one of the ([\d,]+) .+? is selected at random, the probability that the selected .+? is "
                  r"one of those that (.+) is (\d*\.?\d+)\. How many of the ([\d,]+) (.+)\?$", item.stem)
    if not m:
        raise Unreadable("the stem does not have the survey count's shape")
    n1, n2 = int(m.group(1).replace(",", "")), int(m.group(4).replace(",", ""))
    if n1 != n2:
        return [f"the probability is over {n1} members but the question asks about {n2}"]
    if not m.group(5).endswith(" " + m.group(2)):
        return [f"the probability names {m.group(2)!r} but the question asks about {m.group(5)!r}"]
    return judge(item, Q(m.group(3)) * n1)


T5_UNION = [   # grouped_alt1: the same frames with two rounds named together
    (re.compile(r"^" + LEAD_T5 + r" of the .+? chosen in round (\d) or round (\d) (.+)\?$"), "yes_given"),
    (re.compile(r"^If one of the .+? chosen in round (\d) or round (\d) is selected at random, " + ASK_T5
                + r" that the selected .+? is one of those that (.+)\?$"), "yes_given"),
    (re.compile(r"^" + LEAD_T5 + r" of the .+? that (.+) were chosen in round (\d) or round (\d)\?$"),
     "rounds_given"),
    (re.compile(r"^If one of the .+? that (.+) is selected at random, " + ASK_T5
                + r" that the selected .+? was chosen in round (\d) or round (\d)\?$"), "rounds_given"),
]


def check_survey_union(item) -> list[str]:
    T = Printed(item.table)
    bad = T.closure()
    m = re.search(r"sorted by whether they (.+?) \(Yes\) or not \(No\)\.", item.stem)
    if not m or T.row_labels != ["Yes", "No"]:
        raise Unreadable("the intro does not say what the Yes and No rows count")
    qs = question(item.stem)
    for pat, what in T5_UNION:
        q = pat.match(qs)
        if not q:
            continue
        g = q.groups()
        a, b, tr = (g[0], g[1], g[2]) if what == "yes_given" else (g[1], g[2], g[0])
        if tr != m.group(1):
            continue
        if a == b:
            return bad + ["the question names the same round twice"]
        cols = [T.col_labels.index(f"Round {a}"), T.col_labels.index(f"Round {b}")]
        num = T.count([0], cols)
        den = T.count(None, cols) if what == "yes_given" else T.count([0], None)
        return bad + judge(item, Q(num, den))
    raise Unreadable(f"no T5 union frame reads {qs!r}")


READERS.update({
    "prob.two_way.grouped_alt1": check_survey_union,
    "prob.count_from_prob_alt1": check_survey_count,
    "prob.two_way.cell_from_total_alt2": check_survey_cell,
    "prob.freq_grouped_alt5": check_grouped_alt5,
    "prob.two_way.joint_alt2": check_survey_two_way,
    "prob.two_way.conditional_alt2": check_survey_two_way,
})

# ----------------------------------------------------------------- the sweep

def inspect(item) -> list[str]:
    reader = READERS.get(item.template)
    if reader is None:
        raise Unreadable(f"no reader for {item.template!r}")
    return reader(item)


def sweep(per: int, verbose: bool = False, names=None):
    topic = load_topics()["probability"]
    read = made = 0
    defects, unread = [], []
    for name in (names or topic.templates):
        for seed in range(per):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            made += 1
            try:
                bad = inspect(item)
            except Unreadable as exc:
                unread.append(f"{name} seed {seed}: {exc}")
                continue
            read += 1
            for b in bad:
                defects.append(f"{name} seed {seed}: {b}")
    import random as _r
    for s in ([] if names else topic.sources):
        item = s.build(_r.Random(0))
        made += 1
        try:
            bad = inspect(item)
        except Unreadable as exc:
            unread.append(f"source {s.id}: {exc}")
            continue
        read += 1
        for b in bad:
            defects.append(f"source {s.id}: {b}")
    return made, read, defects, unread


def scenario_english() -> list[str]:
    """Every phrase a scenario can print must name the categories it stands for.

    This is the load-bearing assumption of the whole checker: the reader finds
    the event and the condition by matching the stem against the table's
    printed labels, so a scenario whose sentence says "does not have a
    state-level income tax" while its table column says "No state income tax"
    would be read as naming nothing -- or, worse, as naming the opposite
    column. Checking it here means a new scenario cannot be added without the
    proof being re-run.
    """
    from satbank.topics.probability.world import TWO_WAY
    bad = []
    for key, c in sorted(TWO_WAY.items()):
        for axis, sels, labels in (("row", c.row_sels(), [r.label for r in c.rows]),
                                   ("col", c.col_sels(), [x.label for x in c.cols])):
            for sel in sels:
                for form in ("n", "p", "g", "pl"):
                    phrase = getattr(sel, form) or sel.p
                    got = match_labels(phrase, labels)
                    if got != tuple(sorted(sel.idx)):
                        bad.append(
                            f"{key}.{axis} {sel.label or sel.n!r}: the {form} phrase "
                            f"{phrase!r} reads as {[labels[i] for i in got]}, not as "
                            f"{[labels[i] for i in sel.idx]}")
    return bad


def alt_english() -> list[str]:
    """The m1 siblings' sentences, every scenario and every category, must name
    exactly the printed label they stand for -- the same proof as
    `scenario_english`, for the scenarios that live in `families/variety.py`."""
    from satbank.topics.probability.families import variety as V
    bad = []
    for scen in (V.NEAR_ALT1, V.NEAR_ALT2):
        for key, c in sorted(scen.items()):
            labels = [lab for lab, _ in c.cols]
            for j, (lab, phrase) in enumerate(c.cols):
                for fw in V.FRAC_NAMES.values():
                    qs = c.ask.format(col=phrase, frac=fw)
                    got = match_labels(qs, labels)
                    if got != (j,):
                        bad.append(f"nearest {key}: {qs!r} reads as "
                                   f"{[labels[i] for i in got]}, not [{lab!r}]")
                    if [w for w in FRAC_WORDS if w in qs.lower()] != [fw]:
                        bad.append(f"nearest {key}: {qs!r} names the wrong fraction")
    for key, c in sorted(V.BIG.items()):
        for axis, sels, labels in (("row", c.rows, [r.label for r in c.rows]),
                                   ("col", c.cols, [x.label for x in c.cols])):
            for sel in sels:
                for form in ("n", "p", "g", "pl"):
                    phrase = getattr(sel, form) or sel.p
                    got = match_labels(phrase, labels)
                    if got != tuple(sel.idx):
                        bad.append(f"marginal {key}.{axis} {sel.label!r}: {phrase!r} "
                                   f"reads as {[labels[i] for i in got]}")
    for scen in (V.PCT_ALT1, V.PCT_ALT2):
        for key, c in sorted(scen.items()):
            rows = [lab for lab, _ in c.rows]
            for mult, mw in V.MULT_WORDS.items():
                sent = c.ratio.format(mult=mw, Mult=mw.capitalize())
                try:
                    got = ratio_columns(sent, list(c.cols))
                except Unreadable as exc:
                    bad.append(f"percent {key}: {exc}")
                    continue
                if got != (1, mult):
                    bad.append(f"percent {key}: {sent!r} reads as {got}")
            for i, (lab, phrase) in enumerate(c.rows):
                qs = c.ask.format(row=phrase)
                m = ASK_AT.search(qs)
                r, k = match_labels(qs[:m.start()], rows), match_labels(qs[m.end():],
                                                                        list(c.cols))
                if r != (i,) or k != (1,):
                    bad.append(f"percent {key}: {qs!r} reads as rows {r}, cols {k}")
    return bad


def depth_english() -> list[str]:
    """The m2 tables (`families/depth.py`): every phrase of every category
    names exactly its own printed label, the same proof as `scenario_english`."""
    from satbank.topics.probability.families import depth as H
    bad = []
    for key, c in sorted(H.SCEN.items()):
        for axis, sels, labels in (("row", c.rows, [r.label for r in c.rows]),
                                   ("col", c.cols, [x.label for x in c.cols])):
            for sel in sels:
                for form in ("n", "p", "g", "pl"):
                    phrase = getattr(sel, form) or sel.p
                    got = match_labels(phrase, labels)
                    if got != tuple(sel.idx):
                        bad.append(f"depth {key}.{axis} {sel.label!r}: {phrase!r} "
                                   f"reads as {[labels[i] for i in got]}")
    return bad


# ------------------------------------------------------------ fault injection

import copy                                                         # noqa: E402


def _first(pred, names, per=200):
    for name in names:
        for seed in range(per):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            if pred(item):
                return copy.deepcopy(item)
    return None


TWO = ["prob.two_way.marginal", "prob.two_way.joint", "prob.two_way.conditional",
       "prob.two_way.grouped"]


def f_margin():
    """A printed column total that is one more than the column."""
    it = _first(lambda i: i.table and Printed(i.table).margins and i.fmt == "mcq", TWO)
    it.table[-1][1] = str(int(it.table[-1][1].replace(",", "")) + 1)
    return "a printed column total raised by one", it


def f_grand():
    """A grand total that no longer matches its margins."""
    it = _first(lambda i: i.table and Printed(i.table).margins, TWO)
    it.table[-1][-1] = str(int(it.table[-1][-1].replace(",", "")) + 7)
    return "a printed grand total raised by seven", it


def f_key_letter():
    """The right options, the wrong letter."""
    it = _first(lambda i: i.fmt == "mcq", TWO)
    it.answer = "A" if it.answer != "A" else "B"
    return "the key letter moved to a wrong option", it


def f_duplicate():
    """A distractor rewritten to the key's value in another spelling."""
    it = _first(lambda i: i.fmt == "mcq" and "/" in i.choices[0], TWO)
    ki = LETTERS.index(it.answer)
    v = option_value(it.choices[ki])
    wi = next(i for i in range(4) if i != ki)
    it.choices[wi] = f"{v.numerator}/{v.denominator}"
    it.latex_choices = list(it.choices)
    return "a distractor rewritten to the key's own value", it


def f_reverse():
    """The keyed option replaced by P(B|A) -- the conditional the other way."""
    def ok(i):
        if i.fmt != "mcq" or not i.table:
            return False
        T = Printed(i.table)
        try:
            er, ec, cr, cc = read_question(i.stem, T.row_labels, T.col_labels)
        except Unreadable:
            return False
        if not (cr or cc):
            return False
        a, b = T.count(cr, cc), T.count(er, ec)
        return a != b and b and T.count(meet(er, cr), meet(ec, cc))
    it = _first(ok, ["prob.two_way.conditional", "prob.two_way.grouped"])
    T = Printed(it.table)
    er, ec, cr, cc = read_question(it.stem, T.row_labels, T.col_labels)
    num = T.count(meet(er, cr), meet(ec, cc))
    it.choices[LETTERS.index(it.answer)] = f"{num}/{T.count(er, ec)}"
    it.latex_choices = list(it.choices)
    return "the keyed option replaced by the reversed conditional", it


def f_swap_clauses():
    """The stem's event and condition exchanged, the options left alone.

    The only thing that changes is the sentence, so a reader that guessed the
    question instead of reading it would report nothing.
    """
    pat = re.compile(r"(of selecting )(.+?)(, given that (?:the )?\S+ )(.+?)(\?)")
    it = _first(lambda i: i.fmt == "mcq" and pat.search(i.stem),
                ["prob.two_way.conditional", "prob.two_way.grouped"])
    it.stem = pat.sub(lambda m: m.group(1) + m.group(4) + m.group(3) + m.group(2)
                      + m.group(5), it.stem, count=1)
    return "the event and the condition exchanged in the stem", it


def f_grid_reverse():
    """A grid-in answering P(B|A) where the stem asks P(A|B)."""
    def ok(i):
        if i.fmt != "spr" or not i.table:
            return False
        T = Printed(i.table)
        try:
            er, ec, cr, cc = read_question(i.stem, T.row_labels, T.col_labels)
        except Unreadable:
            return False
        return (cr or cc) and T.count(er, ec) and T.count(cr, cc) != T.count(er, ec)
    it = _first(ok, ["prob.two_way.conditional", "prob.two_way.grouped"])
    T = Printed(it.table)
    er, ec, cr, cc = read_question(it.stem, T.row_labels, T.col_labels)
    v = Q(T.count(meet(er, cr), meet(ec, cc)), T.count(er, ec))
    it.answer = f"{v.numerator}/{v.denominator}"
    return "a grid-in answering the reversed conditional", it


def f_grid_long():
    """A grid-in answer too long for the five-character field."""
    it = _first(lambda i: i.fmt == "spr" and i.table, TWO)
    T = Printed(it.table)
    er, ec, cr, cc = read_question(it.stem, T.row_labels, T.col_labels)
    num, den = T.count(meet(er, cr), meet(ec, cc)), T.count(cr, cc)
    it.answer = f"{num * 1000}/{den * 1000}"
    return "a grid-in answer that will not fit the five-character field", it


def f_percent_round():
    """A percent key rounded to the wrong neighbour."""
    it = _first(lambda i: i.fmt == "mcq" and "%" in i.choices[0] and i.table, TWO)
    ki = LETTERS.index(it.answer)
    d = decimals(it.choices[ki])
    v = option_value(it.choices[ki]) * 100 + Q(1, 10 ** d)
    it.choices[ki] = f"{float(v):.{d}f}%"
    it.latex_choices = list(it.choices)
    return "a percent key rounded to the wrong neighbour", it


def f_closest_tie():
    """A second option exactly as far from the exact value as the key.

    The twin is the key's mirror image in the exact value, and it is printed
    as a fraction rather than a decimal because the mirror of a two-place
    decimal usually is not one -- rounding it to two places would destroy the
    tie and the fault would pass for the wrong reason.
    """
    def ok(i):
        return (i.fmt == "mcq" and i.table
                and re.search(r"\bclosest\b", i.stem, re.I)
                and "%" not in i.choices[0])
    it = _first(ok, ["prob.two_way.conditional", "prob.two_way.grouped"], per=400)
    T = Printed(it.table)
    er, ec, cr, cc = read_question(it.stem, T.row_labels, T.col_labels)
    exact = Q(T.count(meet(er, cr), meet(ec, cc)), T.count(cr, cc))
    ki = LETTERS.index(it.answer)
    twin = 2 * exact - option_value(it.choices[ki])
    wi = next(i for i in range(4) if i != ki)
    it.choices[wi] = f"{twin.numerator}/{twin.denominator}"
    it.latex_choices = list(it.choices)
    return "a second option exactly as close as the key on a 'closest to' page", it


def f_second_closest():
    """The second-closest option keyed on a "closest to" page."""
    def ok(i):
        return (i.fmt == "mcq" and i.table
                and re.search(r"\bclosest\b", i.stem, re.I)
                and "%" not in i.choices[0])
    it = _first(ok, ["prob.two_way.conditional", "prob.two_way.grouped"], per=400)
    ki = LETTERS.index(it.answer)
    it.answer = LETTERS[(ki + 1) % 4]
    return "the second-closest option keyed on a 'closest to' page", it


def f_cell():
    """One interior cell of the table changed after the options were built."""
    it = _first(lambda i: i.fmt == "mcq" and i.table and not Printed(i.table).margins,
                ["prob.two_way.conditional", "prob.two_way.joint"], per=400)
    it.table[1][1] = str(int(it.table[1][1].replace(",", "")) + 5)
    return "an interior cell changed after the options were chosen", it


def f_freq_total():
    """A one-way table whose printed total is not the sum of its counts."""
    it = _first(lambda i: i.table and OneWay(i.table).total_row,
                ["prob.freq_table", "prob.freq_grouped"], per=400)
    it.table[-1][1] = str(int(it.table[-1][1].replace(",", "")) + 3)
    return "a frequency table whose printed total is wrong", it


def f_nearest_row():
    """The second-nearest row keyed."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.two_way.nearest_row"], per=400)
    ki = LETTERS.index(it.answer)
    it.answer = LETTERS[(ki + 1) % 4]
    return "the second-nearest row keyed", it


def f_pct_column():
    """A column of percentages that no longer totals 100."""
    it = _first(lambda i: bool(i.table), ["prob.two_way.percent_columns"], per=400)
    it.table[1][1] = f"{int(it.table[1][1].rstrip('%')) + 5}%"
    return "a column of percentages totalling 105%", it


def f_symbolic():
    """Two algebraically equal options on a 'in terms of n' page."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.symbolic"], per=400)
    ki = LETTERS.index(it.answer)
    wi = next(i for i in range(4) if i != ki)
    it.choices[wi] = it.choices[ki].replace("n/(", "(n)/(")
    it.latex_choices = list(it.choices)
    return "two algebraically equal options in terms of n", it


ALTS_G = ["prob.freq_grouped_alt1", "prob.freq_grouped_alt2"]
ALTS_N = ["prob.two_way.nearest_row_alt1", "prob.two_way.nearest_row_alt2"]
ALTS_P = ["prob.two_way.percent_columns_alt1", "prob.two_way.percent_columns_alt2"]


def f_grouped_alt_swap():
    """The two cuts exchanged in a sibling's stem: the reader must take the
    condition from the clause before the ask, not from the order of numbers."""
    it = _first(lambda i: i.fmt == "mcq", ALTS_G, per=400)
    a, b = AT_LEAST.findall(it.stem)[-2:]
    it.stem = it.stem.replace(f"at least {a}", "at least @A").replace(
        f"at least {b}", f"at least {a}").replace("at least @A", f"at least {b}")
    return "a grouped sibling with its two cuts exchanged in the stem", it


def f_nearest_alt():
    """The second-nearest row keyed on a sibling."""
    it = _first(lambda i: i.fmt == "mcq", ALTS_N, per=400)
    ki = LETTERS.index(it.answer)
    it.answer = LETTERS[(ki + 1) % 4]
    return "the second-nearest row keyed on a nearest-row sibling", it


def f_pct_alt_mult():
    """A sibling's stated ratio between the groups changed after the answer."""
    it = _first(lambda i: bool(i.table), ALTS_P, per=400)
    swap = {"twice": "four times", "Twice": "Four times", "three times": "twice",
            "Three times": "Twice", "four times": "three times",
            "Four times": "Three times"}
    m = re.search(r"\b(twice|three times|four times)\b", it.stem, re.I)
    it.stem = it.stem[:m.start()] + swap[m.group(1)] + it.stem[m.end():]
    return "a percent-columns sibling whose ratio between the groups changed", it


def f_pct_alt_big():
    """The sibling's comparison sentence names the groups the other way round."""
    it = _first(lambda i: bool(i.table), ALTS_P, per=400)
    a, b = it.table[0][1], it.table[0][2]
    it.table[0][1], it.table[0][2] = b, a
    return "a percent-columns sibling with its two column headers exchanged", it


def f_three_groups():
    """A stated probability changed after the options were chosen."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.three_groups"], per=400)
    m = re.search(r"\b0\.(\d+)\b", it.stem)
    it.stem = it.stem[:m.start()] + f"0.{int(m.group(1)) + 1}" + it.stem[m.end():]
    return "a three-group page whose stated probability no longer fits the key", it


def f_grouped_hard():
    """The second-closest decimal keyed on the task-5 hard grouped page."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.freq_grouped_hard1"], per=400)
    ki = LETTERS.index(it.answer)
    it.answer = LETTERS[ki + 1 if ki < 3 else ki - 1]
    return "a closest-to grouped page keyed on a neighbouring decimal", it


DEPTH = ["prob.two_way.conditional_hard1", "prob.two_way.fill_then_conditional",
         "prob.reverse_conditional", "prob.count_from_prob_hard1",
         "prob.two_way.missing_event_cell"]


def f_hard1_joint():
    """A "closest to" conditional whose keyed option is replaced by the joint
    probability, printed to the same two places."""
    it = _first(lambda i: "closest" in i.stem, [DEPTH[0]])
    T = Printed(it.table)
    er, ec, cr, cc = read_question(it.stem, T.row_labels, T.col_labels)
    num = T.count(meet(er, cr), meet(ec, cc))
    total = sum(v for r in T.cells for v in r)
    it.choices[LETTERS.index(it.answer)] = f"{float(Q(num, total)):.2f}"
    it.latex_choices = list(it.choices)
    return "a closest-to conditional keyed on the joint probability", it


def f_fill_total():
    """The stated grand total raised by ten after the options were chosen."""
    it = _first(lambda i: i.fmt == "mcq", [DEPTH[1]])
    T = Printed(it.table)
    printed = T.total()
    for t in re.findall(r"\b(\d[\d,]*)\b", it.stem):
        if int(t.replace(",", "")) > printed:
            it.stem = it.stem.replace(t, f"{int(t.replace(',', '')) + 10:,}", 1)
            break
    return "a missing-count page whose stated total no longer fits the key", it


def f_reverse_sizes():
    """The two group sizes exchanged in the reverse-conditional intro."""
    it = _first(lambda i: i.fmt == "mcq", [DEPTH[2]])
    first = _sentences(it.stem)[0]
    a, b = re.findall(r"\b(\d[\d,]*)\b", first)[:2]
    swapped = first.replace(a, "\0").replace(b, a).replace("\0", b)
    it.stem = it.stem.replace(first, swapped, 1)
    return "a reverse-conditional page with its two group sizes exchanged", it


def f_count_later():
    """The later total in a two-date count doubled."""
    it = _first(lambda i: i.fmt == "mcq", [DEPTH[3]])
    m = re.search(r"(?:increased|decreased) to ([\d,]+)", it.stem) or \
        list(re.finditer(r"\b([\d,]+) (?:million|thousand)\b", it.stem))[1]
    later = int(m.group(1).replace(",", ""))
    it.stem = it.stem[:m.start(1)] + f"{later * 2:,}" + it.stem[m.end(1):]
    return "a two-date count whose later total no longer fits the key", it


def f_event_cell_p():
    """The stated probability's denominator raised by one."""
    it = _first(lambda i: i.fmt == "mcq" and re.search(r"is \d+/\d+\.", i.stem),
                [DEPTH[4]])
    m = re.search(r"is (\d+)/(\d+)\.", it.stem)
    it.stem = (it.stem[:m.start()] + f"is {m.group(1)}/{int(m.group(2)) + 1}."
               + it.stem[m.end():])
    return "an x-in-the-event page whose stated probability no longer fits", it


# ---- task 3 group T5 faults

def f_t5_round():
    """A survey conditional whose question names another round than the one keyed."""
    def ok(i):
        return i.fmt == "mcq" and i.params.get("k") is None and re.search(r"round \d", question(i.stem))
    it = _first(ok, ["prob.two_way.conditional_alt2"], per=400)
    T = Printed(it.table)
    q = question(it.stem)
    d = re.search(r"round (\d)", q).group(1)
    for other in range(1, T.nc + 1):
        if str(other) == d:
            continue
        j, o = T.col_labels.index(f"Round {d}"), T.col_labels.index(f"Round {other}")
        if T.cells[0][j] * T.count(None, [o]) != T.cells[0][o] * T.count(None, [j]) and \
                T.cells[0][j] * T.count([0], None) != T.cells[0][o] * T.count([0], None):
            it.stem = it.stem.replace(q, q.replace(f"round {d}", f"round {other}"))
            return "a survey conditional asked about another round", it
    raise RuntimeError("no other round differs")


def f_t5_rows():
    """A survey joint table whose Yes and No rows are printed the wrong way round."""
    def ok(i):
        return i.fmt == "mcq" and i.table[1][1] != i.table[2][1]
    it = _first(ok, ["prob.two_way.joint_alt2"], per=400)
    it.table[1][0], it.table[2][0] = it.table[2][0], it.table[1][0]
    it.table[1], it.table[2] = it.table[2], it.table[1]
    it.table[1][0], it.table[2][0] = "Yes", "No"
    return "a survey table with its Yes and No counts exchanged", it


def f_t5_grouped():
    """A scenario grouped table with one interval above the event's cut raised by one."""
    it = _first(lambda i: i.fmt == "mcq" and i.table[-1][0] != "Total", ["prob.freq_grouped_alt5"])
    it.table[-1][1] = str(int(it.table[-1][1].replace(",", "")) + 1)
    return "a scenario grouped table with its top interval raised by one", it


def f_t5_cell():
    """A survey table with one printed No count raised by five, so the stated sample no longer fits the key."""
    it = _first(lambda i: True, ["prob.two_way.cell_from_total_alt2"])
    it.table[2][1] = str(int(it.table[2][1].replace(",", "")) + 5)
    return "a survey table with a printed count raised by five", it


def f_t5_count():
    """A survey count whose stated probability is changed by 0.01."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.count_from_prob_alt1"])
    m = re.search(r" is (\d*\.\d+)\. How many", it.stem)
    p = Q(m.group(1)) + Q(1, 100)
    it.stem = it.stem.replace(m.group(0), f" is {float(p):g}. How many")
    return "a survey count whose stated probability moved by 0.01", it


def f_t5_union():
    """A merged-rounds conditional whose question names a different pair of rounds."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.two_way.grouped_alt1"])
    q = question(it.stem)
    a, b = re.search(r"round (\d) or round (\d)", q).groups()
    c = next(str(x) for x in (1, 2, 3) if str(x) not in (a, b))
    it.stem = it.stem.replace(q, q.replace(f"round {a} or round {b}", f"round {a} or round {c}"))
    return "a merged-rounds conditional asked about another pair of rounds", it


FAULTS = [f_margin, f_grand, f_key_letter, f_duplicate, f_reverse, f_swap_clauses,
          f_grid_reverse, f_grid_long, f_percent_round, f_closest_tie,
          f_second_closest, f_cell, f_freq_total, f_nearest_row, f_pct_column,
          f_symbolic, f_grouped_alt_swap, f_nearest_alt, f_pct_alt_mult,
          f_pct_alt_big, f_three_groups, f_hard1_joint, f_fill_total,
          f_reverse_sizes, f_count_later, f_event_cell_p, f_grouped_hard,
          f_t5_round, f_t5_rows, f_t5_grouped, f_t5_cell, f_t5_count, f_t5_union]


def selftest() -> int:
    print("scenario English -> printed labels")
    bad = scenario_english() + alt_english() + depth_english()
    for b in bad:
        print(f"  FAIL {b}")
    print(f"  {'FAIL' if bad else 'ok'}: every scenario phrase resolves to the "
          f"categories it names ({len(bad)} mismatches)\n")

    print("injected faults (a fault counts as caught only when the reader reports a")
    print("defect; an Unreadable page is a reader that stopped working, not a catch)")
    caught = 0
    for make in FAULTS:
        try:
            what, item = make()
        except Exception as exc:                                    # noqa: BLE001
            print(f"  FAIL could not build the fault {make.__name__}: "
                  f"{type(exc).__name__}: {exc}")
            continue
        try:
            found = inspect(item)
        except Unreadable as exc:
            print(f"  FAIL {what}: the reader could not read the page ({exc})")
            continue
        if found:
            caught += 1
            print(f"  ok   {what}\n         -> {found[0]}")
        else:
            print(f"  FAIL {what}: not caught")
    print(f"\n  {caught}/{len(FAULTS)} faults caught")
    return 0 if (caught == len(FAULTS) and not bad) else 1


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--per", type=int, default=300)
    ap.add_argument("--show", type=int, default=12)
    ap.add_argument("--template", action="append", help="sweep only this template (repeatable)")
    a = ap.parse_args()
    if a.selftest:
        return selftest()
    made, read, defects, unread = sweep(a.per, names=a.template)
    print(f"{made:,} items built, {read:,} read back from the page")
    for u in unread[:a.show]:
        print(f"  UNREAD {u}")
    if len(unread) > a.show:
        print(f"  ... and {len(unread) - a.show:,} more unreadable")
    for d in defects[:a.show]:
        print(f"  DEFECT {d}")
    if len(defects) > a.show:
        print(f"  ... and {len(defects) - a.show:,} more defects")
    print(f"{len(unread):,} unreadable, {len(defects):,} defects")
    return 1 if (unread or defects) else 0


# ---- task 3 wave 2 scenario siblings (families/scenario_w2.py): readers and one fault each

W2_MARGINAL = [   # (pattern, what it asks)
    (re.compile(r"^If one of the ([\d,]+) .+? is selected at random, what is the probability that the selected "
                r".+? is (not )?one of the .+? that (.+)\?$"), "row"),
    (re.compile(r"^If one of the ([\d,]+) .+? is selected at random, what is the probability that the selected "
                r".+? was chosen in round (\d)\?$"), "col"),
    (re.compile(r"^" + LEAD_T5 + r" of the ([\d,]+) .+? were chosen in round (\d)\?$"), "col"),
    (re.compile(r"^" + LEAD_T5 + r" of the ([\d,]+) (.+)\?$"), "yes"),
]


def check_marginal_alt3(item) -> list[str]:
    """One row or one column total over the whole sample, read from the printed table."""
    T = Printed(item.table)
    bad = T.closure()
    m = re.search(r"sorted by whether they (.+?) \(Yes\) or not \(No\)\.", item.stem)
    if not m or T.row_labels != ["Yes", "No"]:
        raise Unreadable("the intro does not say what the Yes and No rows count")
    trait = m.group(1)
    qs = question(item.stem)
    for pat, what in W2_MARGINAL:
        q = pat.match(qs)
        if not q:
            continue
        n = int(q.group(1).replace(",", ""))
        if n != T.total():
            return bad + [f"the question counts {n} members but the table holds {T.total()}"]
        if what == "row":
            if q.group(3) != trait:
                return bad + [f"the question names the trait {q.group(3)!r}, the table {trait!r}"]
            count = T.count([1 if q.group(2) else 0], None)
        elif what == "yes":
            if not q.group(2).endswith(" " + trait):
                continue
            count = T.count([0], None)
        else:
            lab = f"Round {q.group(2)}"
            if lab not in T.col_labels:
                return bad + [f"the question names {lab}, which the table does not print"]
            count = T.count(None, [T.col_labels.index(lab)])
        return bad + judge(item, Q(count, T.total()))
    raise Unreadable(f"no marginal_alt3 frame reads {qs!r}")


def check_symbolic_alt1(item) -> list[str]:
    """'On one day, n A and k B were sold': the probability of the asked kind, decided for every option in n."""
    m = re.search(r"On one day, (n|[\d,]+) (.+?) and (n|[\d,]+) (.+?) were sold\.", item.stem)
    mm = re.search(r"probability of selecting an? (.+?), in terms of n\?$", item.stem)
    if not m or not mm:
        raise Unreadable(f"cannot read the two counts or the asked kind out of {item.stem!r}")
    c1, g1, c2, g2 = m.groups()
    if (c1 == "n") == (c2 == "n"):
        raise Unreadable("the page must give exactly one count as n")
    phrase = mm.group(1)
    head = words(phrase.split(" of ")[0].split()[-1] if " of " in phrase else phrase.split()[-1])
    asked = words(phrase)
    # the head noun decides ('slice of pizza' is a slice, not a whole pizza), then the other words
    s1 = (len(head & words(g1)), len(asked & words(g1)))
    s2 = (len(head & words(g2)), len(asked & words(g2)))
    if s1 == s2:        # a plural the stemmer leaves apart ('smoothie', 'smoothies'): the head word's first letters
        h = (phrase.split(" of ")[0].split()[-1] if " of " in phrase else phrase.split()[-1])[:5]
        s1, s2 = (any(w.startswith(h) for w in g1.split()),), (any(w.startswith(h) for w in g2.split()),)
    if s1 == s2:
        raise Unreadable(f"{mm.group(1)!r} names both kinds or neither")
    mine = c1 if s1 > s2 else c2
    k = int((c2 if c1 == "n" else c1).replace(",", ""))

    def value(text, n):
        t = text.replace("−", "-").replace(",", "")
        if t.count("/") != 1 or not re.fullmatch(r"[0-9n+() /]+", t):
            return None
        a, b = (int(eval(x.replace("n", f"({n})"), {"__builtins__": {}}, {})) for x in t.split("/"))
        return None if b == 0 else Q(a, b)

    def want(n):
        return Q(n if mine == "n" else k, n + k)
    right = [i for i, ch in enumerate(item.choices)
             if all((v := value(ch, n)) is not None and v == want(n) for n in (7, 13, 29))]
    if len(right) != 1:
        return [f"{len(right)} of the four options equal the probability in n: {item.choices}"]
    if right[0] != LETTERS.index(item.answer):
        return [f"the correct option is {item.choices[right[0]]!r} but "
                f"{item.choices[LETTERS.index(item.answer)]!r} is keyed"]
    return []


def check_rate_share_alt1(item) -> list[str]:
    """A rate per unit of time, a day's total and a first stretch: the fraction done, from the printed numbers."""
    m = re.search(r" ([\d,]+) (?:[a-z\-]+ ){1,3}(?:by size )?(?:per|each) (minute|hour)\b", item.stem)
    t = re.search(r"On a certain day, .+? ([\d,]+) [a-z]+ in all, working at this rate the whole time\.", item.stem)
    d = re.search(r"at the end of the first (\d+) (minute|hour)s?\?$", item.stem)
    if not (m and t and d):
        raise Unreadable(f"cannot read the rate, the day's total and the stretch out of {item.stem!r}")
    if m.group(2) != d.group(2):
        return [f"the rate is per {m.group(2)} but the stretch is in {d.group(2)}s"]
    rate, total, span = (int(x.replace(",", "")) for x in (m.group(1), t.group(1), d.group(1)))
    if total % rate:
        return [f"{total:,} is not a whole number of {m.group(2)}s at {rate:,} each"]
    return judge(item, Q(rate * span, total))


READERS.update({
    "prob.two_way.marginal_alt3": check_marginal_alt3,
    "prob.symbolic_alt1": check_symbolic_alt1,
    "prob.rate_share_alt1": check_rate_share_alt1,
})


def f_w2_marginal():
    """A scenario marginal page whose Yes and No rows are printed the wrong way round."""
    it = _first(lambda i: i.fmt == "mcq" and i.params.get("ev_rows") == [0], ["prob.two_way.marginal_alt3"],
                per=400)
    it.table[1][1:], it.table[2][1:] = it.table[2][1:], it.table[1][1:]
    return "a scenario marginal table with its Yes and No counts exchanged", it


def f_w2_symbolic():
    """Two algebraically equal options on a scenario 'in terms of n' page."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.symbolic_alt1"], per=400)
    ki = LETTERS.index(it.answer)
    wi = next(i for i in range(4) if i != ki)
    top, bot = it.choices[ki].split("/", 1)
    it.choices[wi] = f"({top})/{bot}"
    it.latex_choices = list(it.choices)
    return "two algebraically equal options on a scenario in-terms-of-n page", it


def f_w2_rate_share():
    """A scenario rate-share page keyed one letter off."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.rate_share_alt1"], per=400)
    it.answer = LETTERS[(LETTERS.index(it.answer) + 1) % 4]
    return "a scenario rate-share page keyed one letter off", it


FAULTS.extend([f_w2_marginal, f_w2_symbolic, f_w2_rate_share])


# ---- task 3 wave 3 group W3g (families/scenario_w3.py): the parent's reader reads the page as it is (the
# question names one column by its printed label and one fraction; the options are the table's row labels)

# READERS["prob.two_way.nearest_row_alt3"] = check_nearest_row  # unregistered by the lead 2026-12-07


def f_w3g_nearest():
    """A scenario nearest-round page keyed on the next round."""
    it = _first(lambda i: i.fmt == "mcq", ["prob.two_way.nearest_row_alt3"], per=400)
    it.answer = LETTERS[(LETTERS.index(it.answer) + 1) % 4]
    return "a scenario nearest-round page keyed one letter off", it


# FAULTS.append(f_w3g_nearest)  # unregistered by the lead 2026-12-07


if __name__ == "__main__":
    sys.exit(main())
