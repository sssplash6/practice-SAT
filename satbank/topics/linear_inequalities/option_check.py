"""Read the four printed options back, and check only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct: nothing in the engine reads a wrong option as
mathematics -- they are strings `assemble_text` shuffled. An item with two right
answers therefore passes every gate the engine has, and in this topic two
printed inequalities can describe one solution set while looking nothing alike
(−2x > 6 and x < −3), which is exactly how a second correct answer gets in.

This script closes that hole. It parses the printed option strings back into
relations, decides each option's truth set **by putting numbers in on both sides
of every boundary**, and asserts that exactly one option has the property the
stem asks for and that it is the keyed one. It imports no template, no renderer
and no solver: `generate` is used only to obtain the finished item, in the state
a student would receive it, and the reader below re-implements the printing
rules it needs rather than calling the ones that produced them -- so a renderer
that drops a minus sign or a ≤ is visible here.

    PYTHONPATH=. python3 satbank/topics/linear_inequalities/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 2000 --template ineq.solve_linear

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import re
import sys
from fractions import Fraction as Q

from satbank.item import ItemError
from satbank.registry import generate

MINUS = "−"
SYM = {"<=": "≤", ">=": "≥", "<": "<", ">": ">"}


class Unreadable(Exception):
    """The printed text is not something this reader understands."""


# ------------------------------------------------ printed text -> arithmetic

TOKEN = re.compile(r"\s*(?:(\d+\.\d+|\d+)|([A-Za-zℓ])|([+\-*/()]))")
MIXED = re.compile(r"(?<![\d.])(\d+) (\d+)/(\d+)")


def tokenize(text: str) -> list:
    """The printed expression as tokens. A mixed number, 11 2/3, is one value:
    it is the only place this page puts a space inside a number."""
    t = MIXED.sub(r"(\1+\2/\3)", text.replace(MINUS, "-").replace(",", ""))
    out, i = [], 0
    while i < len(t):
        if t[i].isspace():
            i += 1
            continue
        m = TOKEN.match(t, i)
        if m is None:
            raise Unreadable(f"{text!r} at {t[i:]!r}")
        num, var, op = m.groups()
        out.append(("n", Q(num)) if num else ("v", var) if var else ("o", op))
        i = m.end()
    return out


def compile_expr(text: str):
    """A printed expression as a function of the variables in it.

    Implicit multiplication is what the page prints: 2x, 165(12.7), (72)(16),
    0.20(300). Nothing here knows how the expression was built.
    """
    toks = tokenize(text)
    pos = 0

    def peek():
        return toks[pos] if pos < len(toks) else None

    def eat(op=None):
        nonlocal pos
        tok = peek()
        if tok is None or (op and tok != ("o", op)):
            raise Unreadable(f"{text!r}: expected {op!r}")
        pos += 1
        return tok

    def atom():
        tok = peek()
        if tok is None:
            raise Unreadable(f"{text!r}: ended early")
        if tok == ("o", "("):
            eat("(")
            f = expression()
            eat(")")
            return f
        if tok[0] == "n":
            eat()
            return lambda env, k=tok[1]: k
        if tok[0] == "v":
            eat()
            return lambda env, name=tok[1]: env[name]
        raise Unreadable(f"{text!r}: stray {tok[1]!r}")

    def unary():
        if peek() == ("o", "-"):
            eat("-")
            inner = unary()
            return lambda env: -inner(env)
        return atom()

    def product():
        f = unary()
        while True:
            tok = peek()
            if tok in (("o", "*"), ("o", "/")):
                eat()
                g = unary()
                f = ((lambda env, a=f, b=g: a(env) * b(env)) if tok == ("o", "*")
                     else (lambda env, a=f, b=g: a(env) / b(env)))
            elif tok is not None and (tok[0] in "nv" or tok == ("o", "(")):
                g = unary()                       # 2x, 165(12.7), (72)(16)
                f = lambda env, a=f, b=g: a(env) * b(env)  # noqa: E731
            else:
                return f

    def expression():
        f = product()
        while peek() in (("o", "+"), ("o", "-")):
            tok = eat()
            g = product()
            f = ((lambda env, a=f, b=g: a(env) + b(env)) if tok == ("o", "+")
                 else (lambda env, a=f, b=g: a(env) - b(env)))
        return f

    fn = expression()
    if pos != len(toks):
        raise Unreadable(f"{text!r}: {toks[pos:]} left over")
    return fn


# -------------------------------------------------- printed text -> relations

RELATION = re.compile(r"\s*(≤|≥|<|>)\s*")
VAR = re.compile(r"[A-Za-zℓ]")


def compare(a: Q, op: str, b: Q) -> bool:
    return {"<": a < b, "≤": a <= b, ">": a > b, "≥": a >= b}[op]


class Cmp:
    """One printed comparison, as two sides that can be evaluated."""

    def __init__(self, lhs: str, op: str, rhs: str):
        self.op, self.text = op, f"{lhs} {op} {rhs}"
        self.lhs, self.rhs = compile_expr(lhs), compile_expr(rhs)

    def holds(self, env: dict) -> bool:
        return compare(self.lhs(env), self.op, self.rhs(env))

    def boundary(self, var: str, env: dict):
        """Where this comparison turns over, as the named variable moves.

        Both sides are linear, so two samples fix the crossing exactly; None
        when the comparison does not depend on this variable.
        """
        def gap(t):
            return self.lhs({**env, var: t}) - self.rhs({**env, var: t})

        at0, at1 = gap(Q(0)), gap(Q(1))
        return None if at1 == at0 else -at0 / (at1 - at0)


def chain(text: str) -> list:
    """`1,510 ≤ d ≤ 4,130` as the two comparisons it stands for."""
    parts = RELATION.split(text.strip())
    if len(parts) < 3 or len(parts) % 2 == 0:
        raise Unreadable(text)
    return [Cmp(parts[i], parts[i + 1], parts[i + 2])
            for i in range(0, len(parts) - 2, 2)]


def formula(text: str) -> list:
    """A printed option as OR of AND of comparisons.

    `x < 6 or x > 18` is a union; `x + y ≥ 20, 3x + 4y ≤ 80` and
    `p + 36 > 60, where p ≤ 150` are both conjunctions -- a system and a rider
    are read the same way, because they mean the same thing.
    """
    ors = []
    for part in re.split(r"\s+or\s+", text.strip()):
        rows = []
        for piece in re.split(r",\s*where\s+|,\s+", part):
            rows += chain(piece)
        ors.append(rows)
    return ors


def holds(f: list, env: dict) -> bool:
    return any(all(c.holds(env) for c in rows) for rows in f)


def variables(text: str) -> set:
    return set(VAR.findall(text.replace("or", " ").replace("where", " ")))


def test_points(fs: list, var: str, env: dict) -> list:
    """Every value worth trying: each boundary, a point either side of it, the
    midpoints between them, and a value far outside them all."""
    edges = sorted({c.boundary(var, env) for f in fs for rows in f for c in rows
                    if c.boundary(var, env) is not None})
    if not edges:
        return [Q(-1000), Q(-1), Q(0), Q(1), Q(1000)]
    gaps = [b - a for a, b in zip(edges, edges[1:])]
    step = min(gaps) / 3 if gaps else Q(1)
    step = min(step, Q(1, 4))
    out = set(edges)
    for e in edges:
        out |= {e - step, e + step}
    out |= {a + (b - a) / 2 for a, b in zip(edges, edges[1:])}
    out |= {edges[0] - 1000, edges[-1] + 1000}
    return sorted(out)


def same_set(f1: list, f2: list, slices: list) -> bool:
    """Do these two printed relations describe the same set?

    Decided by evaluation only: every boundary of either one is visited, and a
    value on each side of it is put into both. Two relations that differ by a
    sign that failed to turn over disagree at the first such value.
    """
    for var, env in slices:
        for t in test_points([f1, f2], var, env):
            here = {**env, var: t}
            try:
                if holds(f1, here) != holds(f2, here):
                    return False
            except (KeyError, ZeroDivisionError):
                return False
    return True


def implies(f1: list, f2: list, slices: list) -> bool:
    """Is everything f1 allows also allowed by f2?"""
    for var, env in slices:
        for t in test_points([f1, f2], var, env):
            here = {**env, var: t}
            if holds(f1, here) and not holds(f2, here):
                return False
    return True


def anchors(fs: list, var: str, names: set) -> list:
    """Values of one variable worth pinning another slice to: wherever some
    comparison turns over, and a step either side of it.

    Pinning at arbitrary numbers is not enough. Two four-row systems can both
    be empty on every slice through the origin and still describe different
    sets -- the region that separates them sits at the rows' own boundaries,
    which is where these values come from.
    """
    zero = {n: Q(0) for n in names if n != var}
    vals = set()
    for f in fs:
        for rows in f:
            for c in rows:
                try:
                    edge = c.boundary(var, zero)
                except KeyError:
                    continue
                if edge is not None:
                    vals.add(edge)
    out = set(vals) | {Q(0), Q(1)}
    for v in sorted(vals)[:8]:
        out |= {v - 1, v + 1}
    return sorted(out)[:16]


def slices_for(names: set, fs: list) -> list:
    """One variable moves; the others are pinned where something changes."""
    names = sorted(names)
    if len(names) == 1:
        return [(names[0], {})]
    out = []
    for v in names:
        others = [n for n in names if n != v]
        for other in others:
            for val in anchors(fs, other, set(names)):
                out.append((v, {n: (val if n == other else Q(0))
                                for n in others}))
    return out


# ------------------------------------------------------ small printed things

def number(text: str) -> Q:
    """`205`, `−14`, `97.9°F`, `2,300`: the number an option carries."""
    t = re.sub(r"[^0-9./\-]", "", text.replace(MINUS, "-").replace(",", ""))
    if not t:
        raise Unreadable(text)
    return Q(t)


def point(text: str) -> tuple:
    m = re.fullmatch(r"\(([^,]+),([^,]+)\)", text.strip())
    if m is None:
        raise Unreadable(text)
    return number(m.group(1)), number(m.group(2))


def pairs(text: str) -> list:
    return [point(p) for p in re.findall(r"\([^)]*\)", text)]


def romans(text: str) -> set:
    return set(re.findall(r"\b(I{1,3})\b", text))


def keyed(item) -> int:
    return "ABCD".index(item.answer)


def one_hit(item, hits: list, what: str) -> str:
    """Both halves of the assertion: exactly one right option, and it is keyed."""
    if hits.count(True) != 1:
        raise AssertionError(f"{hits.count(True)} of the four options are "
                             f"correct ({what})")
    if not hits[keyed(item)]:
        raise AssertionError(f"the keyed option is not the correct one ({what})")
    return what


def against(item, truth: str, names=None) -> str:
    """Every option, compared with a relation built from the item's own numbers
    -- never from the renderer that printed the options."""
    want = formula(truth)
    names = names or (variables(truth) | variables(" ".join(item.choices)))
    hits = []
    for c in item.choices:
        got = formula(c)
        hits.append(same_set(want, got, slices_for(names, [want, got])))
    return one_hit(item, hits, "same solution set")


# ------------------------------------------------------------- the checks

def check_solve(item) -> str:
    """Exactly one option describes the same values as the printed inequality."""
    printed = item.stem.split("\n")[0]
    want = formula(printed)
    var = item.params["var"]
    hits = [same_set(want, formula(c), [(var, {})]) for c in item.choices]
    return one_hit(item, hits, "the values the printed inequality allows")


def check_y_range(item) -> str:
    """The y-values the system leaves, worked out from the printed rows."""
    rows = [chain(line)[0] for line in item.stem.split("\n")[:2]]
    u, v = item.params["u"], item.params["v"]
    x_edge = rows[1].boundary(u, {})
    if x_edge is None or not rows[1].holds({u: x_edge + 1}):
        raise Unreadable("the second row does not bound x from below")
    lowest = rows[0].boundary(v, {u: x_edge})
    if lowest is None:
        raise Unreadable("the first row does not bound y")
    strict = ">" if not rows[0].holds({u: x_edge, v: lowest}) else "≥"
    return against(item, f"{v} {strict} {lowest}", {v})


def check_range_solve(item) -> str:
    rate = Q(*item.params["rate"])
    k1, k2, base, var = (Q(item.params["k1"]), Q(item.params["k2"]),
                         item.params["base"], item.params["var"])
    return against(item, f"{k1}*{base} ≤ {base} + {rate}*{var} ≤ {k2}*{base}",
                   {base, var})


def check_triangle(item) -> str:
    a, b = (Q(int(n)) for n in
            re.search(r"side lengths of (\d+) and (\d+)", item.stem).groups())
    var = item.params["var"]
    return against(item, f"{abs(a - b)} < {var} < {a + b}", {var})


def check_dimension(item) -> str:
    p = item.params
    cap, height, factor = Q(p["cap"]), Q(p["height"]), Q(*p["factor"])
    var = p["var"]
    return against(item, f"0 < {var} ≤ {(cap - height) / (2 * (1 + factor))}",
                   {var})


def check_model_two(item) -> str:
    p = item.params
    a, b = Q(*p["a"]), Q(*p["b"])
    return against(item, f"{a}*{p['u']} + {b}*{p['v']} {SYM[p['op']]} "
                         f"{Q(p['total'])}", {p["u"], p["v"]})


def check_model_one(item) -> str:
    """The relation the situation means, written here from its numbers alone."""
    p, v = item.params, item.params["var"]
    shape = p["shape"]
    if shape == "perimeter":
        truth = f"2*{v} + {2 * Q(p['length'])} {SYM[p['op']]} {Q(p['total'])}"
    elif shape == "payback":
        truth = f"{Q(p['install'])} < ({Q(p['before'])} - {Q(p['after'])})*{v}"
    elif shape == "two_group":
        truth = (f"{Q(p['n1'])}*({v} + {Q(p['gap'])}) + {Q(p['n2'])}*{v} "
                 f"{SYM[p['op']]} {Q(p['total'])}")
    elif shape == "race":
        truth = f"{v} + {Q(p['ride'])} > {Q(p['walk'])}"
    elif shape == "mean":
        total = sum(Q(s) for s in p["scores"])
        n = len(p["scores"]) + 1
        truth = f"({v} + {total})/{n} {SYM[p['op']]} {Q(p['target'])}"
    elif shape == "share":
        half, first, pct = Q(p["half"]), Q(p["first"]), Q(p["pct"])
        truth = (f"{v} + {first} > {pct / 100}*({2 * half}), "
                 f"where {v} ≤ {half}")
    else:
        raise Unreadable(f"no truth for shape {shape!r}")
    return against(item, truth, {v})


def check_model_system(item) -> str:
    p, u, v = item.params, item.params["u"], item.params["v"]
    shape = p["shape"]
    if shape == "count_cost":
        truth = (f"{u} + {v} ≥ {Q(p['least'])}, "
                 f"{Q(p['a'])}*{u} + {Q(p['b'])}*{v} ≤ {Q(p['budget'])}")
    elif shape == "ratio":
        left = (f"{Q(*p['w1'])}*{u} + {Q(*p['w2'])}*{v}" if p["weights"]
                else f"{u} + {v}")
        truth = (f"{left} ≤ {Q(p['cap'])}, "
                 f"{u} {SYM[p['ratio_op']]} {Q(p['k'])}*{v}")
    elif shape == "staffing":
        truth = (f"{Q(p['pay1'])}*{u} + {Q(p['pay2'])}*{v} ≤ {Q(p['budget'])}, "
                 f"{u} + {v} ≥ {Q(p['staff'])}, {u} ≥ {Q(p['min1'])}, "
                 f"{v} ≥ {Q(p['min2'])}")
    else:
        raise Unreadable(f"no truth for shape {shape!r}")
    return against(item, truth, {u, v})


def check_band_extremes(item) -> str:
    p = item.params
    return against(item, f"{Q(*p['lo'])} ≤ {p['var']} ≤ {Q(*p['hi'])}",
                   {p["var"]})


def check_band_scale(item) -> str:
    p = item.params
    lo, hi, rate, var = Q(*p["lo"]), Q(*p["hi"]), Q(*p["rate"]), p["var"]
    if p["shape"] == "divide":
        truth = f"{rate / hi} ≤ {var} ≤ {rate / lo}"
    else:
        truth = f"{rate * lo} {SYM[p['op']]} {var} {SYM[p['op']]} {rate * hi}"
    return against(item, truth, {var})


def check_band_formula(item) -> str:
    p = item.params
    lo, hi = Q(*p["lo"]), Q(*p["hi"])
    mult, off, var = Q(*p["mult"]), Q(*p["off"]), p["var"]
    return against(item, f"{off + mult * lo} {SYM[p['op']]} {var} "
                         f"{SYM[p['op']]} {off + mult * hi}", {var})


def check_which_interval(item) -> str:
    """Exactly one interval keeps every value it allows past the threshold."""
    thr = Q(re.search(r"more than ([\d,.]+) ", item.stem).group(1)
            .replace(",", ""))
    var = re.search(r"values of (\w+), in", item.stem).group(1)
    above = formula(f"{var} > {thr}")
    hits = [implies(formula(c), above, [(var, {})]) for c in item.choices]
    return one_hit(item, hits, "every value past the threshold")


def check_value_in_range(item) -> str:
    p = item.params
    lo, hi, n = Q(*p["lo"]), Q(*p["hi"]), Q(p["n"])
    hits = [lo * n <= number(c) <= hi * n for c in item.choices]
    return one_hit(item, hits, "the only value inside the band")


def _extreme(p, satisfied, want: str) -> int:
    """The greatest or least whole number the condition allows, by trying them."""
    works = [k for k in range(1, 5000) if satisfied(k)]
    if not works:
        raise Unreadable("no whole number satisfies the condition")
    return max(works) if want == "greatest" else min(works)


def check_whole_bound(item) -> str:
    p = item.params
    fee, rate = Q(*p["fee"]), Q(*p["rate"])
    limit, scale = Q(*p["limit"]), Q(*p["scale"])
    want = _extreme(p, lambda k: compare(scale * (fee + rate * k),
                                         SYM[p["op"]], limit), p["want"])
    hits = [number(c) == want for c in item.choices]
    return one_hit(item, hits, f"the {p['want']} whole number that works")


def check_pair_max(item) -> str:
    p = item.params
    w1, w2, cap = Q(*p["w1"]), Q(*p["w2"]), Q(*p["cap"])
    least = int(p["least"])
    best = max(h for h in range(0, least + 6)
               if w1 * max(0, least - h) + w2 * h <= cap)
    hits = [number(c) == best for c in item.choices]
    return one_hit(item, hits, "the largest load that fits")


def check_greatest_value(item) -> str:
    p = item.params
    bound = Q(p["m"]) * Q(p["y"]) + Q(p["sign"]) * Q(p["k"])
    op = SYM[p["op"]]
    # the extreme allowed value: it satisfies the bound and nothing past it does
    hits = []
    for c in item.choices:
        v = number(c)
        hits.append(compare(v, op, bound) and
                    not compare(v + (1 if op == "≤" else -1), op, bound))
    return one_hit(item, hits, "the extreme value the bound allows")


def check_point(item) -> str:
    ask = item.params["ask"]
    if ask == "system":
        x, y = point(re.search(r"The point (\([^)]*\))", item.stem).group(1))
        hits = [holds(formula(c), {"x": x, "y": y}) for c in item.choices]
        return one_hit(item, hits, "the system the point satisfies")
    rows = formula("\n".join(item.stem.split("\n")[:len(item.params["rows"])])
                   .replace("\n", ", "))
    if ask == "point":
        hits = [holds(rows, dict(zip("xy", point(c)))) for c in item.choices]
        return one_hit(item, hits, "the point that satisfies every row")
    if ask == "table":
        hits = [all(holds(rows, dict(zip("xy", p))) for p in pairs(c))
                for c in item.choices]
        return one_hit(item, hits, "the table whose every pair satisfies it")
    listed = re.findall(r"^(I{1,3})\. (\(.*\))$", item.stem, re.M)
    good = {name for name, text in listed
            if holds(rows, dict(zip("xy", point(text))))}
    hits = [romans(c) == good for c in item.choices]
    return one_hit(item, hits, "the pairs that satisfy the inequality")


def check_interpret(item) -> str:
    """The options are sentences, so the property is read out of the sentence:
    which numbers it puts where, and whether what it then claims is true."""
    p = item.params
    if p["shape"] == "pair":
        first, second, cap = Q(p["first"]), Q(p["second"]), Q(p["cap"])
        hits = []
        for c in item.choices:
            m = re.search(rf"{p['n1']} ([\d,]+) and {p['n2']} ([\d,]+), its "
                          rf"{p['measure']} is (.+?) ([\d,]+)\.", c)
            if m is None:
                hits.append(False)
                continue
            a, b, word, limit = (number(m.group(1)), number(m.group(2)),
                                 m.group(3), number(m.group(4)))
            said = {"less than or equal to": "≤", "greater than or equal to": "≥",
                    "less than": "<", "greater than": ">"}.get(word)
            hits.append(said is not None and (a, b) == (first, second) and
                        compare(2 * (a + b), said, limit) and
                        compare(2 * (a + b), SYM[p["op"]], cap))
        return one_hit(item, hits, "the pair read in the order the stem names")
    shown = re.search(r"interpretation of (\d+)(\w) in", item.stem)
    var = shown.group(2)
    goods = re.search(r"purchase (\w) ([\w -]+?) and (\w) ([\w -]+?) for",
                      item.stem)
    thing = goods.group(2) if goods.group(1) == var else goods.group(4)
    hits = [c.startswith("The total amount") and c.endswith(thing)
            for c in item.choices]
    return one_hit(item, hits, "the total spent on the term's own goods")


# ------------------------------------------------ the m1 siblings (wave m1)

STEM_NUMBER = re.compile(r"(?<![\w.])\$?(\d[\d,]*(?:\.\d+)?)(?![A-Za-z\d])")


def stem_numbers(item) -> list:
    """Every number the stem prints, in order, as an exact value."""
    return [Q(m.replace(",", "")) for m in STEM_NUMBER.findall(item.stem)]


def two_numbers(item) -> tuple:
    """The two distinct numbers a one-step stem prints, smaller first."""
    vals = sorted(set(stem_numbers(item)))
    if len(vals) != 2:
        raise Unreadable(f"expected two numbers in the stem, read {vals}")
    return vals[0], vals[1]


def check_triangle_alt(item) -> str:
    """The two printed lengths, read off the stem: the third lies between."""
    a, b = two_numbers(item)
    var = item.params["var"]
    return against(item, f"{b - a} < {var} < {a + b}", {var})


def check_shortfall(item) -> str:
    """Printed: the requirement and what is already done; the rest is the gap."""
    have, need = two_numbers(item)
    want = _extreme(None, lambda k: have + k >= need, "least")
    hits = [number(c) == want for c in item.choices]
    return one_hit(item, hits, "the least amount still needed")


def check_per_unit(item) -> str:
    """Printed: the amount for one unit and the limit; the words give the side."""
    rate, cap = two_numbers(item)
    p = item.params
    return against(item, f"{rate}*{p['var']} {SYM[p['op']]} {cap}", {p["var"]})


# a grid-in has no options, so what is checked is the typed key itself,
# recomputed from the numbers the stem prints

def _typed(item) -> Q:
    return Q(item.answer.replace(",", ""))


def spr_budget(item) -> str:
    p = item.params
    printed = {v for v in stem_numbers(item)}
    if printed != {Q(p["fee"]), Q(p["price"]), Q(p["budget"])}:
        raise Unreadable(f"the stem prints {printed}, not the fee, price and "
                         f"budget")
    best = max(k for k in range(0, 10000)
               if p["fee"] + p["price"] * k <= p["budget"])
    if _typed(item) != best:
        raise AssertionError(f"keyed {item.answer}, but {best} is the most")
    return "the greatest whole count the budget allows"


def spr_perimeter(item) -> str:
    d, limit = two_numbers(item)
    best = max(w for w in range(0, 10000) if 2 * w + 2 * (w + d) <= limit)
    if _typed(item) != best:
        raise AssertionError(f"keyed {item.answer}, but {best} is the widest")
    return "the greatest whole width the perimeter allows"


def spr_packages(item) -> str:
    size, need = two_numbers(item)
    best = min(k for k in range(1, 10000) if size * k >= need)
    if _typed(item) != best:
        raise AssertionError(f"keyed {item.answer}, but {best} is the fewest")
    return "the least whole number of packages"


# ------------------------------------------------- the Bluebook kinds (C2)

def _table_pairs(text: str) -> list:
    m = re.fullmatch(r"x: ([^;]+); y: (.+)", text.strip())
    if m is None:
        raise Unreadable(text)
    xs = [number(v) for v in m.group(1).split(", ")]
    ys = [number(v) for v in m.group(2).split(", ")]
    if len(xs) != len(ys):
        raise Unreadable(f"{text!r}: the two columns differ in length")
    return list(zip(xs, ys))


def check_table(item) -> str:
    """The printed rows above the question, and every pair of every table."""
    lines = item.stem.split("\n")[:-1]
    rows = formula(", ".join(lines))
    hits = [all(holds(rows, {"x": x, "y": y}) for x, y in _table_pairs(c))
            for c in item.choices]
    return one_hit(item, hits, "the table whose every pair is a solution")


def check_rate_goal(item) -> str:
    rate, goal = two_numbers(item)
    want = _extreme(None, lambda k: rate * k >= goal, "least")
    hits = [number(c) == want for c in item.choices]
    return one_hit(item, hits, "the least time that reaches the goal")


def check_fee_rate(item) -> str:
    p = item.params
    printed = set(stem_numbers(item))
    if printed != {Q(p["fee"]), Q(p["rate"]), Q(p["cap"])}:
        raise Unreadable(f"the stem prints {printed}, not the fee, rate and cap")
    return against(item, f"{p['fee']} + {p['rate']}*{p['var']} {SYM[p['op']]} "
                         f"{p['cap']}", {p["var"]})


def check_two_price(item) -> str:
    p = item.params
    a, b = Q(*p["a"]), Q(*p["b"])
    return against(item, f"{a}*{p['u']} + {b}*{p['v']} {SYM[p['op']]} "
                         f"{p['total']}", {p["u"], p["v"]})


def check_consecutive(item) -> str:
    """m times the target against the sum of two others, d less (more)."""
    p = item.params
    step, var = p["step"], p["var"]
    i, j = p["pair"]
    sign = "-" if p["sign"] > 0 else "+"
    truth = (f"{p['m']}*({var} + {step * (p['target'] - 1)}) {SYM[p['op']]} "
             f"({var} + {step * (i - 1)}) + ({var} + {step * (j - 1)}) "
             f"{sign} {p['d']}")
    return against(item, truth, {var})


def _fit(pairs):
    """Pixel to value along one axis, from its first and last printed label."""
    (p0, v0), (p1, v1) = pairs[0], pairs[-1]
    k = (v1 - v0) / (p1 - p0)
    return lambda px: v0 + k * (px - p0)


def _snap(v) -> Q:
    return Q(v).limit_denominator(100)


def check_graph(item) -> str:
    """Read the drawn figure back: the boundary line from its two ends, the
    shaded side from the middle of the shaded polygon, and solid or dashed
    from the line's own style -- then compare every option with that."""
    svg = item.figure or ""
    xl = [(Q(x), number(t)) for x, t in
          re.findall(r'class="lb xl" x="([\d.]+)"[^>]*>([^<]+)<', svg)]
    yl = [(Q(y) - 4, number(t)) for y, t in
          re.findall(r'class="lb yl" x="[\d.]+" y="([\d.]+)"[^>]*>([^<]+)<',
                     svg)]
    if len(xl) < 2 or len(yl) < 2:
        raise Unreadable("the axes do not carry two labels each")
    fx, fy = _fit(xl), _fit(yl)
    line = re.search(r'<line class="bd" x1="([\d.]+)" y1="([\d.]+)" '
                     r'x2="([\d.]+)" y2="([\d.]+)"([^/]*)/>', svg)
    poly = re.search(r'<polygon class="sh" points="([^"]+)"', svg)
    if line is None or poly is None:
        raise Unreadable("no boundary line or no shaded region drawn")
    xa, ya, xb, yb = (Q(v) for v in line.groups()[:4])
    strict = "stroke-dasharray" in line.group(5)
    a = (_snap(fx(xa)), _snap(fy(ya)))
    b = (_snap(fx(xb)), _snap(fy(yb)))
    corners = [tuple(Q(v) for v in c.split(",")) for c in poly.group(1).split()]
    mx = sum(c[0] for c in corners) / len(corners)
    my = sum(c[1] for c in corners) / len(corners)
    inside = (fx(mx), fy(my))
    if a[0] == b[0]:
        above = inside[0] > a[0]
        op = (">" if above else "<") + ("" if strict else "=")
        truth = f"x {SYM.get(op, op)} {a[0]}"
    else:
        slope = (b[1] - a[1]) / (b[0] - a[0])
        icpt = a[1] - slope * a[0]
        above = inside[1] > slope * inside[0] + icpt
        op = (">" if above else "<") + ("" if strict else "=")
        truth = f"y {SYM.get(op, op)} {slope}*x + {icpt}"
    return against(item, truth, {"x", "y"})


# ----------------------------------------------- math wave m2 (depth.py)

KWORDS = {"twice": 2, "three times": 3, "four times": 4}


def check_system_hard(item) -> str:
    """The cap and the two rates are read off the stem in the order it prints
    them; the k-times condition and its direction from its own words."""
    p = item.params
    cap, w1, w2 = stem_numbers(item)[:3]
    m = re.search(r"(at least|at most|no more than) (twice|three times|four "
                  r"times) (?:as many|the number)", item.stem)
    if m is None:
        raise Unreadable("no k-times condition in the stem")
    op = "≥" if m.group(1) == "at least" else "≤"
    k = KWORDS[m.group(2)]
    truth = f"{w1}*{p['u']} + {w2}*{p['v']} ≤ {cap}, {p['u']} {op} {k}*{p['v']}"
    return against(item, truth, {p["u"], p["v"]})


def _line(row) -> tuple:
    """A printed row y ⋈ mx + b, as its slope and intercept, by evaluation."""
    b0, b1 = row.boundary("y", {"x": Q(0)}), row.boundary("y", {"x": Q(1)})
    if b0 is None or b1 is None:
        raise Unreadable(f"{row.text} does not bound y")
    return b1 - b0, b0


def check_y_hard(item) -> str:
    """The coordinate the question asks about, worked out from the two printed
    rows by moving into the region the other row allows."""
    lines = item.stem.split("\n")
    rows = [chain(lines[0])[0], chain(lines[1])[0]]
    asks_x = "x-coordinates" in item.stem or "values of x" in item.stem \
        or "value of x" in item.stem
    if not asks_x:
        xrow = next(r for r in rows if r.boundary("y", {"x": Q(0)}) is None)
        yrow = next(r for r in rows if r is not xrow)
        edge = xrow.boundary("x", {})
        inward = 1 if xrow.holds({"x": edge + 1}) else -1
        m, b = _line(yrow)
        at_edge = m * edge + b
        below = yrow.holds({"x": edge, "y": at_edge - 1})
        falling_in = m * inward < 0
        if below != falling_in:
            raise Unreadable("the bound on y does not close")
        return against(item, f"y {'<' if below else '>'} ({at_edge})", {"y"})
    # both rows bound y: one from below (it holds for a very large y), one from
    # above; a point exists exactly where the lower line is under the upper
    lo = next(r for r in rows if r.holds({"x": Q(0), "y": Q(10 ** 6)}))
    up = next(r for r in rows if r is not lo)
    (m1, b1), (m2, b2) = _line(lo), _line(up)
    return against(item, f"({m1})*x + ({b1}) < ({m2})*x + ({b2})", {"x"})


def check_interpret_hard(item) -> str:
    """Each option sentence is read for what kind of quantity it names and
    which group it names; the printed piece is read for the same two things."""
    p = item.params
    shown = re.search(r"[Tt]he inequality (.+?) represents", item.stem)
    if shown is None:
        raise Unreadable("no displayed inequality in the stem")
    shown = shown.group(1)
    extra = re.search(r"(\d[\d,]*)\(([A-Za-z]) ([+−-]) (\d[\d,]*)\)", shown)
    plain = re.search(r"(?<![\d(,])(\d[\d,]*)([A-Za-z])(?![\w(])", shown)
    if extra is None or plain is None:
        raise Unreadable(f"cannot read the two groups in {shown!r}")
    n_extra, n_plain = number(extra.group(1)), number(plain.group(1))
    roots = [p["root1"], p["root2"]]

    def owner(count) -> str:
        found = [r for r in roots if re.search(
            rf"\b{count}\s+(?:\S+\s+){{0,2}}?{r}", item.stem)]
        if len(found) != 1:
            raise Unreadable(f"cannot tell which group has {count}")
        return found[0]

    groups = {owner(n_extra): n_extra, owner(n_plain): n_plain}
    root_extra = owner(n_extra)
    root_plain = next(r for r in roots if r != root_extra)
    piece = re.search(r"interpretation of (.+?) in this context", item.stem)
    piece = piece.group(1)
    if re.fullmatch(r"[\d,]+\(.*\)", piece):
        want = ("total", root_extra)
    elif "+" in piece or "−" in piece:
        want = ("unit", root_extra)
    else:
        want = ("total", root_plain)

    def says(c) -> tuple:
        named = [r for r in roots if r in c]
        if c.startswith("The difference"):
            return ("gap", None)
        if c.startswith("The number of"):
            return ("count", named[0] if len(named) == 1 else None)
        if c.startswith("The total"):
            if len(named) != 1:
                return ("all", None)
            counts = [number(t) for t in re.findall(r"\b\d[\d,]*\b", c)]
            if counts != [groups[named[0]]]:
                return ("total?", named[0])
            return ("total", named[0])
        if " one " in c:
            return ("unit", named[0] if len(named) == 1 else None)
        raise Unreadable(f"cannot read the option {c!r}")

    hits = [says(c) == want for c in item.choices]
    return one_hit(item, hits, "what the printed piece stands for")


def check_membership(item) -> str:
    """Five dollar amounts, in the order every stem prints them: the fee, the
    member's charge per use, and the three prices without the membership."""
    amounts = [number(t) for t in re.findall(r"\$([\d,]+(?:\.\d+)?)",
                                             item.stem)]
    if len(amounts) != 5:
        raise Unreadable(f"expected five dollar amounts, read {amounts}")
    fee, a, top = amounts[0], amounts[1], max(amounts[2:])
    least = next(k for k in range(1, 5000) if fee + a * k < top * k)
    hits = [number(c) == least for c in item.choices]
    return one_hit(item, hits, "the least count at which it could cost less")


def check_which_interval_alt(item) -> str:
    """The threshold and its direction from the stem, the variable from the
    options; exactly one interval may lie entirely past the threshold."""
    m = re.search(r"(more|less) than ([\d,]+)", item.stem)
    if m is None:
        raise Unreadable("no threshold in the stem")
    thr = number(m.group(2))
    var = sorted(variables(item.choices[0]))[0]
    past = formula(f"{var} {'>' if m.group(1) == 'more' else '<'} {thr}")
    hits = [implies(formula(c), past, [(var, {})]) for c in item.choices]
    return one_hit(item, hits, "every value past the threshold")


def check_payback_med(item) -> str:
    """Before, installation and after, in the order every stem prints them."""
    before, install, after = (number(t) for t in
                              re.findall(r"\$([\d,]+)", item.stem))
    var = item.params["var"]
    return against(item, f"{install} < ({before} - {after})*{var}", {var})


# ------------------------------- task 3 scenario siblings (meeting 2026-12-07)
# The situation comes from the scenario library, so these readers take the
# question from the template's own sentence and check that every number the
# answer depends on is printed on the page.

def _printed(item, *vals) -> None:
    """Every value the answer depends on appears among the stem's numbers."""
    have = set(stem_numbers(item))
    missing = [v for v in vals if Q(v) not in have]
    if missing:
        raise Unreadable(f"the stem does not print {missing}")


# the questions name n by the case's own letter, defined in a "Let k be ..."
# sentence (blind solve 2026-12-07: "cars" let the first car be counted)
LIM = r"\$?(?P<lim>[\d,.]*\d)[^?]*"
ASKS_N = [(re.compile(r"If (?P<x>\w) must be a whole number, what is the "
                      r"greatest value of (?P=x) that keeps the total within "
                      r"this limit\?$"), "<=", "greatest"),
          (re.compile(r"What is the greatest possible value of (?P<x>\w) that "
                      r"keeps the total within this limit\?$"), "<=", "greatest"),
          (re.compile(r"What is the greatest whole-number value of (?P<x>\w) "
                      r"possible within this limit\?$"), "<=", "greatest"),
          (re.compile(r"What is the least whole-number value of (?P<x>\w) "
                      r"needed to meet this requirement\?$"), ">=", "least"),
          (re.compile(r"What is the least whole-number value of (?P<x>\w) for "
                      r"which the total would be more than " + LIM + r"\?$"),
           ">", "least"),
          (re.compile(r"What is the greatest whole-number value of (?P<x>\w) "
                      r"for which the total would still be less than " + LIM +
                      r"\?$"), "<", "greatest")]

ASKS = [(re.compile(r"What is the greatest whole number of .+? that keeps the "
                    r"total within this limit\?$"), "<=", "greatest"),
        (re.compile(r"If the number of .+? must be a whole number, what is the "
                    r"greatest number of .+? that keeps the total within this "
                    r"limit\?$"), "<=", "greatest"),
        (re.compile(r"What is the greatest whole number of .+? possible within "
                    r"this limit\?$"), "<=", "greatest"),
        # the medium frame, counted things only, with no whole-number cue
        (re.compile(r"What is the greatest number of .+? that keeps the total "
                    r"within this limit\?$"), "<=", "greatest"),
        (re.compile(r"What is the least whole number of .+? needed to meet "
                    r"this requirement\?$"), ">=", "least"),
        (re.compile(r"What is the least whole number of .+? for which the total "
                    r"would be more than \$?([\d,.]*\d)[^?]*\?$"), ">", "least"),
        (re.compile(r"What is the greatest whole number of .+? for which the "
                    r"total would still be less than \$?([\d,.]*\d)[^?]*\?$"),
         "<", "greatest")]


def _asked_count(item) -> int:
    """The whole number the question asks for, from the question sentence and
    the printed fixed amount, amount per unit and limit."""
    p = item.params
    fee, rate, limit = Q(*p["fee"]), Q(*p["rate"]), Q(*p["limit"])
    _printed(item, fee, rate, limit)
    for pat, op, want in ASKS_N:
        m = pat.search(item.stem)
        if m is None:
            continue
        if not re.search(rf"Let {m.group('x')} be the ", item.stem):
            raise Unreadable(f"the stem never says what {m.group('x')} counts")
        if "lim" in m.groupdict() and number(m.group("lim")) != limit:
            raise AssertionError(f"the question names {m.group('lim')}, not "
                                 f"the limit {limit}")
        return _extreme(p, lambda k: compare(fee + rate * k, SYM[op], limit),
                        want)
    for pat, op, want in ASKS:
        m = pat.search(item.stem)
        if m is None:
            continue
        if m.groups() and number(m.group(1)) != limit:
            raise AssertionError(f"the question names {m.group(1)}, not the "
                                 f"limit {limit}")
        return _extreme(p, lambda k: compare(fee + rate * k, SYM[op], limit),
                        want)
    raise Unreadable("the question sentence has no shape this reader knows")


def check_bound_scn(item) -> str:
    """ineq.whole_number_bound_alt2 (both formats) and budget_max_grid_alt2."""
    want = _asked_count(item)
    if item.fmt == "spr":
        if _typed(item) != want:
            raise AssertionError(f"keyed {item.answer}, but the question asks "
                                 f"for {want}")
        return "the whole number the question asks for"
    hits = [number(c) == want for c in item.choices]
    return one_hit(item, hits, "the whole number the question asks for")


def check_fee_rate_scn(item) -> str:
    p = item.params
    fee, rate, cap = Q(*p["fee"]), Q(*p["rate"]), Q(*p["cap"])
    _printed(item, fee, rate, cap)
    return against(item, f"{fee} + {rate}*{p['var']} {SYM[p['op']]} {cap}",
                   {p["var"]})


TWO_AMOUNTS = re.compile(r"each .+? is \$?([\d,.]*\d)[^,]*, and the .+? each "
                         r".+? is \$?([\d,.]*\d)")
TWO_BOUND = re.compile(r"must be (at most|at least|less than|greater than) "
                       r"\$?([\d,.]*\d)")
TWO_VARS = re.compile(r", where (\w) is .+ and (\w) is .+\?$")
WORD_OP = {"at most": "≤", "at least": "≥", "less than": "<",
           "greater than": ">"}


def check_two_item_scn(item) -> str:
    """The two amounts, in the order the stem prints them, attached to the
    letters in the order the stem defines them, against the printed bound."""
    a = TWO_AMOUNTS.search(item.stem)
    b = TWO_BOUND.search(item.stem)
    v = TWO_VARS.search(item.stem)
    if not (a and b and v):
        raise Unreadable("stem does not have the scenario sibling's shape")
    ca, cb = number(a.group(1)), number(a.group(2))
    op, total = WORD_OP[b.group(1)], number(b.group(2))
    u, w = v.group(1), v.group(2)
    return against(item, f"{ca}*{u} + {cb}*{w} {op} {total}", {u, w})


BAND_SAID = re.compile(r"is (more than|at least) ([\d,.]*\d) (but less than|and "
                       r"at most) ([\d,.]*\d)\.(?: Assume [^.]+ is empty at "
                       r"the start\.)? Which inequality represents all "
                       r"possible values of (\w+),")


# the medium frame (official 2.8): the rate runs over a range, x is fixed
RATE_SPAN = re.compile(r"\$?([\d,.]*\d) to \$?([\d,.]*\d)\b")
FIXED_X = re.compile(r"Suppose .+? is ([\d,.]*\d)\.(?: Assume [^.]+ is empty at "
                     r"the start\.)? Which inequality represents "
                     r"all possible values of (\w+),")


def check_band_span(item) -> str:
    """The range of the rate and the fixed x, read off the stem; y is x times the
    rate, and nothing else is printed."""
    m, f = RATE_SPAN.search(item.stem), FIXED_X.search(item.stem)
    if m is None or f is None:
        raise Unreadable("stem does not state a range of the rate and one x")
    lo, hi = number(m.group(1)), number(m.group(2))
    x, var = number(f.group(1)), f.group(2)
    if sorted(stem_numbers(item)) != sorted([lo, hi, x]):
        raise Unreadable(f"expected the range and one x, read {stem_numbers(item)}")
    return against(item, f"{x * lo} ≤ {var} ≤ {x * hi}", {var})


def check_band_scn(item) -> str:
    """The range of x and the rate, read off the stem; y is the rate times x."""
    m = BAND_SAID.search(item.stem)
    if m is None:
        return check_band_span(item)
    lo, hi, var = number(m.group(2)), number(m.group(4)), m.group(5)
    op = "<" if m.group(1) == "more than" else "≤"
    rest = list(stem_numbers(item))
    for v in (lo, hi):
        rest.remove(v)
    if len(rest) != 1:
        raise Unreadable(f"expected one rate besides the range, read {rest}")
    rate = rest[0]
    return against(item, f"{rate * lo} {op} {var} {op} {rate * hi}", {var})


# ----------------------------- task 3 wave 2 scenario siblings (scenario2.py)

LET_TWO = re.compile(r"Let (\w) represent .+?, and let (\w) represent ")
SYS_COUNT = re.compile(r"at least ([\d,]+) of these items in all, and their "
                       r"total \w+ can be no more than \$?([\d,.]*\d)")
SYS_RATIO = re.compile(r"The total \w+ can be no more than \$?([\d,.]*\d)[^,]*, "
                       r"and .+? must be at least (twice|three times|four "
                       r"times) ")
KTIMES = {"twice": 2, "three times": 3, "four times": 4}


def check_system_scn(item) -> str:
    """The amounts, the count or ratio and the limit, read off the stem."""
    a, lets = TWO_AMOUNTS.search(item.stem), LET_TWO.search(item.stem)
    if not (a and lets):
        raise Unreadable("stem does not have the wave-2 system's shape")
    ca, cb = number(a.group(1)), number(a.group(2))
    u, v = lets.group(1), lets.group(2)
    m = SYS_COUNT.search(item.stem)
    if m:
        truth = (f"{u} + {v} ≥ {number(m.group(1))}, "
                 f"{ca}*{u} + {cb}*{v} ≤ {number(m.group(2))}")
    else:
        m = SYS_RATIO.search(item.stem)
        if m is None:
            raise Unreadable("no count or ratio condition read")
        truth = (f"{ca}*{u} + {cb}*{v} ≤ {number(m.group(1))}, "
                 f"{u} ≥ {KTIMES[m.group(2)]}*{v}")
    return against(item, truth, {u, v})


PAIR_SAID = re.compile(r"at least ([\d,]+) of these items in all, and their "
                       r"total \w+ can be at most \$?([\d,.]*\d)")


def check_pair_scn(item) -> str:
    """The most of the second kind, by trying every split of the least count."""
    a, m = TWO_AMOUNTS.search(item.stem), PAIR_SAID.search(item.stem)
    if not (a and m):
        raise Unreadable("stem does not have the wave-2 pair shape")
    w1, w2 = number(a.group(1)), number(a.group(2))
    least, cap = int(number(m.group(1))), number(m.group(2))
    fits = [h for h in range(0, least + 1) if w1 * (least - h) + w2 * h <= cap]
    if not fits:
        raise AssertionError("no load of the least count fits under the limit")
    hits = [number(c) == max(fits) for c in item.choices]
    return one_hit(item, hits, "the most of the second kind that fits")


WORD_REL = {"less than or equal to": "≤", "greater than or equal to": "≥",
            "less than": "<", "greater than": ">"}


def check_interpret_scn(item) -> str:
    """A pair statement is true when it puts the numbers where the stem names
    them and claims what the printed inequality claims; a term is the total
    for the kind of item its own letter counts."""
    head, body = item.stem.split("\n", 1)
    pair = re.search(r"\(ℓ, w\) = \(([\d,.]+), ([\d,.]+)\)", body)
    if pair:
        lhs, op, rhs = RELATION.split(head)
        cap = number(rhs)
        first, second = number(pair.group(1)), number(pair.group(2))
        hits = []
        for c in item.choices:
            m = re.search(r"has a length of ([\d,.]+) \w+ and a width of "
                          r"([\d,.]+) \w+, its perimeter is (.+?) ([\d,.]*\d) "
                          r"\w+\.$", c)
            said = WORD_REL.get(m.group(3)) if m else None
            hits.append(said == op and number(m.group(4)) == cap and
                        (number(m.group(1)), number(m.group(2))) ==
                        (first, second) and
                        compare(2 * (first + second), said, cap))
        return one_hit(item, hits, "the pair read in the order the stem names")
    shown = re.search(r"interpretation of [\d,.]+(\w) in", body)
    defs = re.search(r"where (\w) is the number of (.+?) and (\w) is the number "
                     r"of (.+?)\. Which", body)
    if not (shown and defs):
        raise Unreadable("stem does not have the wave-2 term shape")
    thing = defs.group(2) if defs.group(1) == shown.group(1) else defs.group(4)
    hits = [c.startswith("The total ") and c.endswith(f" of the {thing}")
            for c in item.choices]
    return one_hit(item, hits, "the total for the term's own kind of item")


SPR_CHECKS = {
    "ineq.budget_max_grid_alt1": spr_budget,
    "ineq.perimeter_limit_grid_alt1": spr_perimeter,
    "ineq.whole_number_bound_easy2": spr_packages,
    # task 3 scenario siblings; the whole-number reader takes both formats
    "ineq.whole_number_bound_alt2": check_bound_scn,
    "ineq.budget_max_grid_alt2": check_bound_scn,
}

# a template that normally grids in still has an option set to check; ask for it
KWARGS = {"ineq.greatest_value": {"fmt": "mcq"},
          "ineq.pair_max_alt1": {"fmt": "mcq"},
          "ineq.whole_number_bound": {"fmt": "mcq"},
          "ineq.pair_max_alt3": {"fmt": "mcq"},
          "ineq.whole_number_bound_alt1": {"fmt": "mcq"}}

CHECKS = {
    "ineq.solve_linear": check_solve,
    "ineq.y_range_from_system": check_y_range,
    "ineq.range_solve": check_range_solve,
    "ineq.triangle_third_side": check_triangle,
    "ineq.allowable_dimension": check_dimension,
    "ineq.model_two_var": check_model_two,
    "ineq.model_one_var": check_model_one,
    "ineq.model_system": check_model_system,
    "ineq.band_from_extremes": check_band_extremes,
    "ineq.band_scale": check_band_scale,
    "ineq.band_formula": check_band_formula,
    "ineq.which_interval": check_which_interval,
    "ineq.value_in_range": check_value_in_range,
    "ineq.whole_number_bound": check_whole_bound,
    "ineq.pair_max": check_pair_max,
    "ineq.greatest_value": check_greatest_value,
    "ineq.point_solution": check_point,
    "ineq.interpret": check_interpret,
    "ineq.pair_max_alt1": check_pair_max,
    "ineq.triangle_third_side_alt1": check_triangle_alt,
    "ineq.range_solve_alt1": check_range_solve,
    "ineq.allowable_dimension_alt1": check_dimension,
    "ineq.band_scale_alt1": check_band_scale,
    "ineq.whole_number_bound_easy1": check_shortfall,
    "ineq.model_one_var_easy1": check_per_unit,
    "ineq.table_solution": check_table,
    "ineq.band_from_extremes_alt1": check_band_extremes,
    "ineq.whole_number_bound_easy3": check_rate_goal,
    "ineq.model_one_var_easy2": check_fee_rate,
    "ineq.model_two_var_alt1": check_two_price,
    "ineq.consecutive_model": check_consecutive,
    "ineq.graph_shaded": check_graph,
    # math wave m2
    "ineq.model_system_hard1": check_system_hard,
    "ineq.y_range_from_system_hard1": check_y_hard,
    "ineq.graph_shaded_hard1": check_graph,
    "ineq.interpret_hard1": check_interpret_hard,
    "ineq.whole_number_bound_hard1": check_membership,
    "ineq.band_formula_alt1": check_band_formula,
    "ineq.which_interval_alt1": check_which_interval_alt,
    "ineq.model_one_var_med1": check_payback_med,
    # meeting 2026-12-07 task 5: corrected siblings
    "ineq.band_scale_alt2": check_band_scale,
    "ineq.band_scale_alt3": check_band_scale,
    "ineq.pair_max_alt2": check_pair_max,
    "ineq.pair_max_alt3": check_pair_max,
    "ineq.value_in_range_alt1": check_value_in_range,
    "ineq.whole_number_bound_alt1": check_whole_bound,
    "ineq.whole_number_bound_easy3_alt1": check_rate_goal,
    # meeting 2026-12-07 task 3: scenario siblings (stem readers)
    "ineq.model_one_var_easy2_alt1": check_fee_rate_scn,
    "ineq.model_two_var_alt2": check_two_item_scn,
    "ineq.band_scale_alt4": check_band_scn,
    # task 3 wave 2 (scenario2.py)
    "ineq.model_system_alt1": check_system_scn,
    "ineq.pair_max_alt4": check_pair_scn,
    "ineq.interpret_alt1": check_interpret_scn,
}


# ----------------------------- task 3 wave 3 scenario siblings (scenario_w3.py)
# Stem readers: the range and the variable are read off the printed sentences, never off the params, except
# where noted (which of two printed amounts is the rate).

W3_MINMAX = re.compile(r"the minimum .+? (?:was|is) \$?([\d,.]*\d), and the maximum (?:was|is) \$?([\d,.]*\d)\.")
W3_VAR = re.compile(r"(?:, where (\w) is |If (\w) is )")


def check_band_extremes_w3(item) -> str:
    """ineq.band_from_extremes_alt2: the recorded minimum and maximum, both included. 'Represents' asks for the
    same set; 'must be true' asks for the one option every recorded value satisfies."""
    m, v = W3_MINMAX.search(item.stem), W3_VAR.search(item.stem)
    if m is None or v is None:
        raise Unreadable("stem does not state a minimum, a maximum and the variable")
    lo, hi, var = number(m.group(1)), number(m.group(2)), v.group(1) or v.group(2)
    # blind solve: the key must not be the only option printing both recorded values; two wrong options at least
    # carry both, with the mistake in the signs or the order
    carry = [{lo, hi} <= {number(t) for t in re.findall(r"[\d,.]*\d", c)} for c in item.choices]
    if sum(carry) < 3:
        raise AssertionError(f"{sum(carry) - 1} wrong options print both recorded values, not two or more")
    truth = formula(f"{lo} ≤ {var} ≤ {hi}")
    if "which inequality must be true" in item.stem:
        hits = [implies(truth, formula(c), [(var, {})]) for c in item.choices]
        return one_hit(item, hits, "the one option every recorded value satisfies")
    return against(item, f"{lo} ≤ {var} ≤ {hi}", {var})


W3_COUNT_SAID = re.compile(r"Suppose .+? is (more than|at least) ([\d,.]*\d) (but less than|and at most) "
                           r"([\d,.]*\d)\. Which inequality represents all possible values of (\w),")
W3_FIXED_COUNT = re.compile(r"Suppose .+? is ([\d,.]*\d)\. Which inequality represents all possible values of "
                            r"(\w),")
W3_RATE_SPAN = re.compile(r"\$?([\d,.]*\d) to \$?([\d,.]*\d)\b")


def check_band_formula_w3(item) -> str:
    """ineq.band_formula_alt2. 'count': the range of the count and the variable from the Suppose sentence, the
    two other printed numbers must be the fixed amount and the rate (params say which is which). 'rate': the range
    of the rate and the count from the page, and the one other number is the fixed amount."""
    p = item.params
    nums = list(stem_numbers(item))
    m = W3_COUNT_SAID.search(item.stem)
    if m:
        lo, hi, var = number(m.group(2)), number(m.group(4)), m.group(5)
        op = "<" if m.group(1) == "more than" else "≤"
        for x in (lo, hi):
            nums.remove(x)
        off, mult = Q(*p["off"]), Q(*p["mult"])
        for x in (off, mult):
            if x not in nums:
                raise AssertionError(f"the page prints {nums}, not the fixed amount {off} and the rate {mult}")
            nums.remove(x)
    else:
        r, f = W3_RATE_SPAN.search(item.stem), W3_FIXED_COUNT.search(item.stem)
        if r is None or f is None:
            raise Unreadable("stem states neither a range of the count nor a range of the rate")
        lo, hi, mult, var, op = number(r.group(1)), number(r.group(2)), number(f.group(1)), f.group(2), "≤"
        for x in (lo, hi, mult):
            nums.remove(x)
        if len(nums) == 1:
            off = nums[0]
        else:
            # the setup prints other numbers too (an age, a size): the fixed amount must be among them
            off = Q(*p["off"])
            if off not in nums:
                raise AssertionError(f"the page prints {nums}, not the fixed amount {off}")
    return against(item, f"{off + mult * lo} {op} {var} {op} {off + mult * hi}", {var})


W3_BETWEEN = re.compile(r"(?:was|is) between \$?([\d,.]*\d) and \$?([\d,.]*\d), inclusive\.")
W3_ATLEAST = re.compile(r"(?:was|is) at least \$?([\d,.]*\d) but no more than \$?([\d,.]*\d)\. .*? for all ([\d,]+) ")


def check_value_in_range_w3(item) -> str:
    """ineq.value_in_range_alt2: one value inside an inclusive range, or the total of n values each inside it."""
    m = W3_BETWEEN.search(item.stem)
    if m:
        lo, hi, n = number(m.group(1)), number(m.group(2)), Q(1)
    else:
        m = W3_ATLEAST.search(item.stem)
        if m is None:
            raise Unreadable("stem states no range")
        lo, hi, n = number(m.group(1)), number(m.group(2)), number(m.group(3))
    hits = [n * lo <= number(c) <= n * hi for c in item.choices]
    return one_hit(item, hits, "the only value the range allows")


CHECKS.update({
    "ineq.band_from_extremes_alt2": check_band_extremes_w3,
    "ineq.band_formula_alt2": check_band_formula_w3,
    "ineq.value_in_range_alt2": check_value_in_range_w3,
})


def _w3_faults() -> list:
    """(task 3 wave 3) one fault per scenario sibling of scenario_w3.py."""
    out = []
    # a recorded-range band keyed one letter along
    item = generate("ineq.band_from_extremes_alt2", 0)
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    out.append(("a scenario recorded range keyed one letter along", item,
                CHECKS["ineq.band_from_extremes_alt2"]))
    # a recorded range whose wrong options print one recorded value each, so the key alone carries both
    item = generate("ineq.band_from_extremes_alt2", 0)
    k, var = keyed(item), item.params["var"]
    item.choices = [c if i == k else f"{var} ≥ {1000 + i}" for i, c in enumerate(item.choices)]
    out.append(("a scenario recorded range whose key is the only option with both recorded values", item,
                CHECKS["ineq.band_from_extremes_alt2"]))
    # a formula band whose stem prints a fixed amount one more than the one the key was worked out from
    item = generate("ineq.band_formula_alt2", next(s for s in range(60) if generate(
        "ineq.band_formula_alt2", s).params["form"] == "rate"))
    off = Q(*item.params["off"])
    def _txt(v):
        return f"{int(v):,}" if v.denominator == 1 else f"{float(v):.2f}"
    printed = _txt(off)
    item.stem = re.sub(rf"(?<![\d,.]){re.escape(printed)}(?![\d,]|\.\d)", _txt(off + 1), item.stem, count=1)
    out.append(("a scenario formula band whose fixed amount is printed one higher", item,
                CHECKS["ineq.band_formula_alt2"]))
    # a value-in-range item with a second value inside the range
    item = generate("ineq.value_in_range_alt2", 0)
    k = keyed(item)
    item.choices = [item.choices[k] if i == (k + 1) % 4 else c for i, c in enumerate(item.choices)]
    out.append(("a scenario value-in-range item with a second allowed value", item,
                CHECKS["ineq.value_in_range_alt2"]))
    return out


# ------------------------------------------------- proving the check bites

def selftest() -> int:
    """Ten faults, injected on purpose. A check nobody has seen fail is worth
    nothing, so each of these must be reported, and by the right half of the
    assertion."""
    cases = []

    # 1. a distractor that is the key again with its rows in another order: the
    #    same conditions, and a different string, so nothing that compares
    #    strings would see it
    item = generate("ineq.model_system", 3)
    rows = item.choices[keyed(item)].split(", ")
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = ", ".join(rows[1:] + rows[:1])
    cases.append(("a second correct system", item, CHECKS["ineq.model_system"]))

    # 2. the right answer attached to the wrong letter
    item = generate("ineq.solve_linear", 4)
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("the key moved a letter", item, CHECKS["ineq.solve_linear"]))

    # 3. a distractor rewritten as the key's own inequality, multiplied through
    #    by a negative number -- the sign rule, correctly applied, twice
    item = generate("ineq.solve_linear", 9)
    key = item.choices[keyed(item)]
    var, op, bound = RELATION.split(key)
    flip = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}[op]
    twin = f"-2{var} {flip} {-2 * Q(bound.replace(MINUS, '-'))}"
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 2) % 4] = twin
    cases.append(("the key again, times −2", item, CHECKS["ineq.solve_linear"]))

    # 4. (m1) an easy modelling item whose distractor is the key doubled
    #    through: a second correct inequality in a different printed form
    item = generate("ineq.model_one_var_easy1", 5)
    p = item.params
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = (f"{2 * p['rate']}{p['var']} "
                                           f"{SYM[p['op']]} {2 * p['cap']}")
    cases.append(("the easy key again, times 2", item,
                  CHECKS["ineq.model_one_var_easy1"]))

    # 5. (m1) a grid-in keyed one package short
    item = generate("ineq.whole_number_bound_easy2", 2)
    item.answer = str(int(item.answer) - 1)
    cases.append(("a grid-in key one short", item,
                  SPR_CHECKS["ineq.whole_number_bound_easy2"]))

    # 6. (m1 C2) a graph whose dashed boundary is drawn solid: the figure no
    #    longer shows the keyed strict inequality
    item = generate("ineq.graph_shaded", 0, shape="slanted", m=2, b=-3, op="<")
    item.figure = item.figure.replace(' stroke-dasharray="7 5"', "")
    cases.append(("a dashed boundary drawn solid", item,
                  CHECKS["ineq.graph_shaded"]))

    # 7. (m2) a standard-form graph option replaced by the key multiplied
    #    through by -1 with its relation turned: the same half-plane again
    item = generate("ineq.graph_shaded_hard1", 1)
    key = item.choices[keyed(item)]
    lhs, op, rhs = RELATION.split(key)
    flip = {"<": ">", ">": "<", "≤": "≥", "≥": "≤"}[op]
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = f"-({lhs}) {flip} -({rhs})"
    cases.append(("the graph key again, times −1", item,
                  CHECKS["ineq.graph_shaded_hard1"]))

    # 8. (m2) an interpretation item whose key is moved a letter
    item = generate("ineq.interpret_hard1", 2)
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("the interpretation key moved a letter", item,
                  CHECKS["ineq.interpret_hard1"]))

    # 9. (m2) a membership item whose dearest price is printed as the middle
    #    one: the keyed count no longer follows from the page
    item = generate("ineq.whole_number_bound_hard1", 0, scene="yoga", fee=40,
                    a=3, prices=[10, 12, 14])
    item.stem = item.stem.replace("$14", "$11")
    cases.append(("a membership stem that no longer gives the key", item,
                  CHECKS["ineq.whole_number_bound_hard1"]))

    # 10. (task 5) a corrected band sibling whose new product-form distractor
    #     is replaced by the key with its products worked out: the same band
    item = generate("ineq.band_scale_alt2", 3)
    p = item.params
    lo, hi, rate = Q(*p["lo"]), Q(*p["hi"]), Q(*p["rate"])
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = (f"{rate * lo} {SYM[p['op']]} "
                                           f"{p['var']} {SYM[p['op']]} "
                                           f"{rate * hi}")
    cases.append(("a corrected band sibling with a second right band", item,
                  CHECKS["ineq.band_scale_alt2"]))

    # 11. (task 3) a scenario band whose new product-form option is replaced
    #     by the key with its products worked out: a second right band
    item = generate("ineq.band_scale_alt4", 3)
    p = item.params
    lo, hi, rate = Q(*p["lo"]), Q(*p["hi"]), Q(*p["rate"])
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = (f"{rate * lo} {SYM[p['op']]} "
                                           f"{p['var']} {SYM[p['op']]} "
                                           f"{rate * hi}")
    cases.append(("a scenario band with a second right band", item,
                  CHECKS["ineq.band_scale_alt4"]))

    # 11b. (task 3 review) a medium scenario band (official 2.8's shape: the rate
    #      over a range, x fixed) whose stem prints one more unit of x than the
    #      options were built from: the keyed band no longer fits the page
    item = generate("ineq.band_scale_alt4", 0, tier="medium")
    m = FIXED_X.search(item.stem)
    item.stem = (item.stem[:m.start(1)] + str(number(m.group(1)) + 1)
                 + item.stem[m.end(1):])
    cases.append(("a scenario rate band whose stem prints another x", item,
                  CHECKS["ineq.band_scale_alt4"]))

    # 12. (task 3) a scenario whole-number grid-in keyed with the count one
    #     past the answer (the rounding the item is about, done wrong)
    item = generate("ineq.whole_number_bound_alt2", 0, fmt="spr", flip=False)
    item.answer = str(int(item.answer) + (1 if item.params["want"] == "greatest"
                                          else -1))
    cases.append(("a scenario whole-number key rounded the wrong way", item,
                  SPR_CHECKS["ineq.whole_number_bound_alt2"]))

    # 13. (task 3) a scenario two-item stem that prints the two amounts the
    #     other way round: the keyed option no longer matches the page
    item = generate("ineq.model_two_var_alt2", 4)
    m = TWO_AMOUNTS.search(item.stem)
    one, two = m.group(1), m.group(2)
    item.stem = (item.stem[:m.start(1)] + two + item.stem[m.end(1):m.start(2)]
                 + one + item.stem[m.end(2):])
    cases.append(("a scenario two-item stem with its amounts swapped", item,
                  CHECKS["ineq.model_two_var_alt2"]))

    # 14. (task 3) a scenario fee model whose distractor is the key doubled
    #     through: a second correct inequality in another printed form
    item = generate("ineq.model_one_var_easy2_alt1", 5)
    p = item.params
    item.choices = list(item.choices)
    item.choices[(keyed(item) + 1) % 4] = (
        f"{2 * Q(*p['fee'])} + {2 * Q(*p['rate'])}{p['var']} "
        f"{SYM[p['op']]} {2 * Q(*p['cap'])}")
    cases.append(("a scenario fee model with the key again, times 2", item,
                  CHECKS["ineq.model_one_var_easy2_alt1"]))

    # 15. (task 3 wave 2) a scenario system whose ratio row is printed the
    #     other way round in the key: the keyed option no longer fits the page
    item = generate("ineq.model_system_alt1", 0, frame="ratio")
    p = item.params
    item.choices = list(item.choices)
    rows = item.choices[keyed(item)].split(", ")
    item.choices[keyed(item)] = f"{rows[0]}, {p['k']}{p['u']} ≥ {p['v']}"
    cases.append(("a scenario system keyed with its ratio turned round", item,
                  CHECKS["ineq.model_system_alt1"]))

    # 16. (task 3 wave 2) a scenario pair-max stem whose limit is printed
    #     lower than the one the key was worked out from
    item = generate("ineq.pair_max_alt4", 1)
    m = PAIR_SAID.search(item.stem)
    a = TWO_AMOUNTS.search(item.stem)
    low = str(number(m.group(2)) - (number(a.group(2)) - number(a.group(1))))
    item.stem = item.stem[:m.start(2)] + low + item.stem[m.end(2):]
    cases.append(("a scenario pair-max stem with a lower limit", item,
                  CHECKS["ineq.pair_max_alt4"]))

    # 17. (task 3 wave 2) a scenario pair statement keyed with the pair read
    #     the other way round
    item = generate("ineq.interpret_alt1", 0, shape="pair")
    item.answer = next(L for L, why in zip("ABCD", item.reasons)
                       if why.startswith("read the pair in the other order, "))
    cases.append(("a scenario pair statement keyed in the other order", item,
                  CHECKS["ineq.interpret_alt1"]))

    cases += _w3_faults()

    bad = 0
    for what, item, checker in cases:
        try:
            checker(item)
            print(f" FAIL  {what}: not caught")
            bad = 1
        except (AssertionError, Unreadable) as exc:
            print(f"  ok   {what}: {exc}")
    return bad


def check_sources() -> int:
    """The same assertions, over the 46 official option sets as transcribed."""
    import random
    from satbank.topic import load_topics

    bad = 0
    for src in load_topics()["linear_inequalities"].sources:
        item = src.build(random.Random(0))
        if item.fmt != "mcq":
            continue
        checker = CHECKS.get(item.template)
        if checker is None:
            print(f" ????  {src.id}: no check for {item.template}")
            continue
        try:
            checker(item)
        except (AssertionError, Unreadable) as exc:
            bad += 1
            print(f" FAIL  {src.id} ({item.template}): {exc}")
            print(item.pretty())
    print(f"\n{'all official option sets read back' if not bad else bad}"
          f"{'' if not bad else ' official option sets have two right answers'}")
    return 1 if bad else 0


# ------------------------------------------------------------------ driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=600,
                    help="seeds to try per template (default 600)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--quiet", action="store_true")
    ap.add_argument("--selftest", action="store_true",
                    help="inject ten faults and show each one caught")
    ap.add_argument("--sources", action="store_true",
                    help="check the 46 official option sets instead of draws")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.sources:
        return check_sources()

    worst, checked = 0, 0
    for name in args.template or list(CHECKS) + list(SPR_CHECKS):
        checker = CHECKS.get(name) or SPR_CHECKS[name]
        made, skipped, bad, what = 0, 0, 0, ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed, **KWARGS.get(name, {}))
            except ItemError:
                continue
            if item.fmt != "mcq" and name not in SPR_CHECKS:
                skipped += 1
                continue
            made += 1
            try:
                what = checker(item)
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1 and not args.quiet:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
        checked += made
        mark = "  ok  " if not bad else " FAIL "
        tail = f", {skipped} grid-ins" if skipped else ""
        print(f"{mark} {name:<26} {made:>5,} items{tail}, {bad} defects  ({what})")
        worst |= 1 if bad else 0
    print(f"\n{checked:,} option sets read back")
    return worst


if __name__ == "__main__":
    sys.exit(main())
