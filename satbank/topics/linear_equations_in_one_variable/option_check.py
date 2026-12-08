"""Read the four printed options back, and check only one of them is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct, because nothing in the engine reads a wrong
option as mathematics: `assemble_text` takes four strings, shuffles them and
records which one is the key; `audit` re-derives the key from the parameters;
`structure` counts surface forms and `prose` looks for placeholders. All seven
gate checks stop at the key, so an item with two right answers passes every one
of them and reaches a student as a question with no defensible answer.

This script closes that hole for this topic. It parses the four printed option
strings -- equations, constant pairs, Roman-numeral statement sets, ranges,
sentences and numbers -- back into algebra, decides each option's status from
that algebra alone, and asserts that exactly one option has the property the
stem asks for and that it is the keyed one. Both halves: asserting only that
the key is right is what the engine already does.

The reader shares nothing with the renderer. It is a small tokenizer and a
recursive-descent parser for the printed language of an SAT algebra page --
`9m/7`, `-(1/6)x`, `(17)(11)x`, `782 + 52(t - 2)`, `w^2 + 18w` -- and it
consults no template, no `forms.py` and no item parameter. `generate` is the
only thing imported from the engine, and only to obtain the finished item in
the state a student would receive it.

    PYTHONPATH=. python3 satbank/topics/linear_equations_in_one_variable/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 2000 --template lin1.model_context
    PYTHONPATH=. python3 .../option_check.py --selftest
    PYTHONPATH=. python3 .../option_check.py --sources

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
NEQ = "≠"


class Unreadable(Exception):
    """The printed text is not something this reader understands.

    Raised rather than swallowed: an option shape nobody taught this reader
    about is an unchecked option, which is the thing the script exists to stop.
    """


class NotPolynomial(Unreadable):
    """The printed text divides by the unknown -- readable, but no polynomial.

    `2/c` is a perfectly clear option; it simply cannot be the linear model the
    words describe, so the expression check counts it wrong rather than giving
    up on the item.
    """


# --------------------------------------------------- printed text -> numbers

def plain(text: str) -> str:
    """The typeset minus as a hyphen, and 2,300 as 2300."""
    t = str(text).replace(MINUS, "-").replace("–", "-")
    return re.sub(r"(?<=\d),(?=\d\d\d(?:\D|$))", "", t)


def num(text: str) -> Q:
    """A printed number: 8, -11, 2,300, 9/7, 3.5, $9.50, 40%."""
    t = plain(text).replace("$", "").replace("%", "").replace(" ", "").strip()
    if not t:
        raise Unreadable(f"{text!r} carries no number")
    try:
        if "/" in t:
            a, b = t.split("/", 1)
            return Q(a) / Q(b)
        return Q(t)
    except (ValueError, ZeroDivisionError):
        raise Unreadable(f"{text!r} is not a number") from None


# ------------------------------------------- printed text -> a polynomial

# A polynomial in the one unknown, lowest degree first, as exact Fractions.
# Quadratics appear only among the wrong options of `expression_in_terms`
# ("found the area instead of the perimeter"), and have to be read to be
# refused.

def p_num(v) -> tuple:
    return (Q(v),)


P_VAR = (Q(0), Q(1))


def p_trim(c: list) -> tuple:
    while len(c) > 1 and c[-1] == 0:
        c.pop()
    return tuple(c)


def p_add(a: tuple, b: tuple) -> tuple:
    n = max(len(a), len(b))
    return p_trim([(a[i] if i < len(a) else Q(0)) + (b[i] if i < len(b) else Q(0))
                   for i in range(n)])


def p_neg(a: tuple) -> tuple:
    return tuple(-c for c in a)


def p_sub(a: tuple, b: tuple) -> tuple:
    return p_add(a, p_neg(b))


def p_mul(a: tuple, b: tuple) -> tuple:
    out = [Q(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        for j, y in enumerate(b):
            out[i + j] += x * y
    return p_trim(out)


def p_div(a: tuple, b: tuple) -> tuple:
    if len(b) != 1:
        raise NotPolynomial("a division by the unknown")
    if b[0] == 0:
        raise Unreadable("a division by zero")
    return p_trim([c / b[0] for c in a])


def p_pow(a: tuple, n: int) -> tuple:
    out = p_num(1)
    for _ in range(n):
        out = p_mul(out, a)
    return out


TOKEN = re.compile(r"\s*(?:(?P<num>\d+(?:\.\d+)?)|(?P<name>[a-zA-Z])|(?P<op>[-+*/()^]))")


def tokens(text: str) -> list:
    s = plain(text).strip()
    out, i = [], 0
    while i < len(s):
        m = TOKEN.match(s, i)
        if m is None:
            raise Unreadable(f"{text!r} at {s[i:]!r}")
        i = m.end()
        kind = m.lastgroup
        out.append((kind, m.group(kind)))
    return out


class Reader:
    """expr := term (('+'|'-') term)* ; term := factor (('*'|'/'|juxtaposed) factor)*
    factor := ('-'|'+')* atom ['^' int] ; atom := number | letter | '(' expr ')'

    A letter the environment names is its value; any other letter is the one
    unknown, and a second one makes the text unreadable rather than guessed at.
    """

    def __init__(self, text: str, env: dict):
        self.text, self.t, self.i, self.env = text, tokens(text), 0, env
        self.free: set = set()

    def peek(self) -> tuple:
        return self.t[self.i] if self.i < len(self.t) else (None, None)

    def take(self) -> tuple:
        tok = self.peek()
        self.i += 1
        return tok

    def parse(self) -> tuple:
        if not self.t:
            raise Unreadable(f"{self.text!r} is empty")
        v = self.expr()
        if self.i != len(self.t):
            raise Unreadable(f"{self.text!r} trails {self.t[self.i:]!r}")
        if len(self.free) > 1:
            raise Unreadable(f"{self.text!r} has {len(self.free)} unknowns: "
                             f"{sorted(self.free)}")
        return v

    def expr(self) -> tuple:
        v = self.term()
        while self.peek() in (("op", "+"), ("op", "-")):
            op = self.take()[1]
            r = self.term()
            v = p_add(v, r) if op == "+" else p_sub(v, r)
        return v

    def term(self) -> tuple:
        v = self.factor()
        while True:
            kind, s = self.peek()
            if (kind, s) == ("op", "*"):
                self.i += 1
                v = p_mul(v, self.factor())
            elif (kind, s) == ("op", "/"):
                self.i += 1
                v = p_div(v, self.factor())
            elif kind in ("num", "name") or (kind, s) == ("op", "("):
                v = p_mul(v, self.factor())          # 5x, 2(w + 5), (17)(11)x
            else:
                return v

    def factor(self) -> tuple:
        kind, s = self.peek()
        if (kind, s) == ("op", "-"):
            self.i += 1
            return p_neg(self.factor())
        if (kind, s) == ("op", "+"):
            self.i += 1
            return self.factor()
        v = self.atom()
        if self.peek() == ("op", "^"):
            self.i += 1
            kind, s = self.take()
            if kind != "num" or "." in s:
                raise Unreadable(f"{self.text!r} has a power this reader cannot read")
            v = p_pow(v, int(s))
        return v

    def atom(self) -> tuple:
        kind, s = self.take()
        if kind == "num":
            return p_num(Q(s))
        if kind == "name":
            if s in self.env:
                return p_num(self.env[s])
            self.free.add(s)
            return P_VAR
        if (kind, s) == ("op", "("):
            v = self.expr()
            if self.take() != ("op", ")"):
                raise Unreadable(f"{self.text!r} has an unclosed bracket")
            return v
        raise Unreadable(f"{self.text!r} begins {s!r}")


def poly(text: str, env: dict | None = None) -> tuple:
    """A printed expression as a polynomial in its one unknown."""
    return Reader(text, env or {}).parse()


def unknowns(text: str, env: dict | None = None) -> set:
    r = Reader(text, env or {})
    r.parse()
    return r.free


def eq_unknowns(text: str, env: dict | None = None) -> set:
    """The unknowns of a printed equation -- both sides of it."""
    if text.count("=") != 1:
        raise Unreadable(f"{text!r} is not one equation")
    lhs, rhs = text.split("=")
    return unknowns(lhs, env) | unknowns(rhs, env)


def value(text: str, env: dict | None = None) -> Q:
    """A printed expression that comes out a number, given the values it needs."""
    p = poly(text, env)
    if len(p) != 1:
        raise Unreadable(f"{text!r} still contains an unknown")
    return p[0]


def gathered(eq: str, env: dict | None = None) -> tuple:
    """One printed equation as lhs - rhs, everything moved to the left."""
    if eq.count("=") != 1:
        raise Unreadable(f"{eq!r} is not one equation")
    lhs, rhs = eq.split("=")
    env = env or {}
    a, b = Reader(lhs, env), Reader(rhs, env)
    pa, pb = a.parse(), b.parse()
    if len(a.free | b.free) > 1:
        raise Unreadable(f"{eq!r} has {len(a.free | b.free)} unknowns")
    return p_sub(pa, pb)


def solution(eq: str, env: dict | None = None) -> tuple:
    """('one', value), ('none', None) or ('many', None) -- the solution set of a
    printed equation in one unknown, read off the gathered coefficients."""
    d = gathered(eq, env)
    if len(d) > 2:
        raise Unreadable(f"{eq!r} is not linear")
    a = d[1] if len(d) > 1 else Q(0)
    if a != 0:
        return "one", -d[0] / a
    return ("many", None) if d[0] == 0 else ("none", None)


def solved(eq: str, env: dict | None = None) -> Q:
    kind, v = solution(eq, env)
    if kind != "one":
        raise Unreadable(f"{eq!r} has {kind} solutions")
    return v


def could_be(eq: str, env: dict, spare: str | None, want: str) -> bool:
    """Can the equation have the solution set `want` for some value of the one
    constant still left open?

    `identity_constant`'s third shape prints two constants and asks for one of
    them, so the option is right when *some* value of the other constant makes
    the two sides agree. Both sides are affine in that constant, so reading the
    gathered coefficients at two values of it determines them at every value --
    and a third reading checks that affinity rather than assuming it.
    """
    if spare is None:
        return solution(eq, env)[0] == want
    coef = {}
    for g in (Q(0), Q(1), Q(2)):
        d = gathered(eq, {**env, spare: g})
        if len(d) > 2:
            raise Unreadable(f"{eq!r} is not linear")
        coef[g] = (d[1] if len(d) > 1 else Q(0), d[0])
    (a0, b0), (a1, b1), (a2, b2) = coef[Q(0)], coef[Q(1)], coef[Q(2)]
    da, db = a1 - a0, b1 - b0
    if (a0 + 2 * da, b0 + 2 * db) != (a2, b2):
        raise Unreadable(f"{eq!r} is not affine in {spare!r}")
    if want == "many":                      # a(g) = 0 and b(g) = 0 together
        if da:
            g = -a0 / da
            return b0 + db * g == 0
        return a0 == 0 and (db != 0 or b0 == 0)
    if want == "none":                      # a(g) = 0 while b(g) is not
        if da:
            g = -a0 / da
            return b0 + db * g != 0
        return a0 == 0 and (db != 0 or b0 != 0)
    if da or a0 != 0:                       # some g leaves a coefficient standing
        return True
    return False


# ------------------------------------------------------------ the assertion

def keyed(item) -> int:
    return "ABCD".index(item.answer)


def verdict(item, hits: list, what: str) -> str:
    """Both halves. `hits.count(True) == 1` catches the second right answer;
    `hits[keyed]` catches the right answer attached to the wrong letter."""
    if hits.count(True) != 1:
        right = ", ".join(repr(c) for c, h in zip(item.choices, hits) if h)
        raise AssertionError(f"{hits.count(True)} of the four options are right"
                             + (f": {right}" if right else ""))
    if not hits[keyed(item)]:
        raise AssertionError(f"the right option is {item.choices[hits.index(True)]!r}, "
                             f"but the key is {item.choices[keyed(item)]!r}")
    return what


def one_of(patterns: list, text: str):
    for p in patterns:
        m = p.match(text)
        if m:
            return m
    raise Unreadable(f"no reader for {text!r}")


def R(p: str):
    return re.compile(p)


# ------------------------------- solve the printed equation, then evaluate the ask

ASK_FRAMES = [
    R(r"^(?P<eq>.+?) What value of (?P<ask>\w) is the solution to the given equation\?$"),
    R(r"^(?P<eq>.+?) In the equation above, what is the value of (?P<ask>\w) \?$"),
    R(r"^(?P<eq>.+?) What value of (?P<ask>\w) is the solution of the equation above\?$"),
    R(r"^What value of (?P<ask>\w) satisfies the equation (?P<eq>.+)\?$"),
    R(r"^What is the solution to the equation (?P<eq>.+)\?$"),
    R(r"^What value of (?P<ask>\w) is the solution to the equation (?P<eq>.+)\?$"),
    R(r"^For what value of (?P<ask>\w) does (?P<eq>.+) \?$"),
    R(r"^(?P<eq>.+) If (?P<v>\w) is the solution to the equation above, what is the "
      r"value of (?P<ask>.+)\?$"),
    R(r"^If (?P<eq>.+), what is the value of (?P<ask>.+)\?$"),
    R(r"^(?P<eq>.+?) What is the value of (?P<ask>.+)\?$"),
]


def check_asked_value(item) -> str:
    """The equation is printed in the stem, so the answer is not the engine's to
    assert: solve what is on the page and evaluate what the page asks for."""
    m = one_of(ASK_FRAMES, item.stem)
    eq = m.group("eq")
    names = eq_unknowns(eq)
    if len(names) != 1:
        raise Unreadable(f"{eq!r} does not have one unknown")
    var = names.pop()
    x0 = solved(eq)
    ask = m.groupdict().get("ask") or var
    target = value(ask, {var: x0})
    hits = [num(c) == target for c in item.choices]
    return verdict(item, hits, f"{ask} = {target}")


# ------------------------------------------------------- how many solutions

COUNT_STEMS = [R(r"^How many solutions does the equation (?P<eq>.+) have\?$"),
               R(r"^(?P<eq>.+) How many solutions does the given equation have\?$"),
               R(r"^(?P<eq>.+) How many solutions exist to the equation shown above\?$")]
COUNT_WORDS = {"zero": 0, "none": 0, "exactly one": 1, "exactly 1": 1,
               "exactly two": 2, "exactly 2": 2, "exactly three": 3, "exactly 3": 3,
               "infinitely many": "many", "infinitely many solutions": "many"}
TRUTH_COUNT = {"one": 1, "none": 0, "many": "many"}


def claim_count(text: str):
    key = plain(text).strip().rstrip(".").lower()
    if key not in COUNT_WORDS:
        raise Unreadable(f"{text!r} is not a count this reader knows")
    return COUNT_WORDS[key]


def check_count_solutions(item) -> str:
    """Exactly one option names the number of solutions the printed equation has,
    and no two options name the same number."""
    eq = one_of(COUNT_STEMS, item.stem).group("eq")
    said = [claim_count(c) for c in item.choices]
    if len(set(map(str, said))) != 4:
        raise AssertionError(f"two options give the same solution count: {said}")
    want = TRUTH_COUNT[solution(eq)[0]]
    return verdict(item, [s == want for s in said], f"{want} solution(s)")


# ---------------------------------- the constant that fixes the solution set

CONST_STEM = R(r"^(?P<eq>.+) In the given equation, (?P<detail>.+?)\. If the equation "
               r"has (?P<want>infinitely many solutions|no solution), what is the "
               r"value of (?P<letter>\w)\?$")
NAMED = R(r"^(?P<names>.+?) (?:is a constant|are constants)")


def check_constant(item) -> str:
    """Substitute each printed value back into the printed equation and classify
    what comes out. A distractor that also empties the equation -- or also makes
    it an identity -- is a second right answer."""
    m = CONST_STEM.match(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    eq, letter = m.group("eq"), m.group("letter")
    want = "many" if m.group("want").startswith("infinitely") else "none"
    named = NAMED.match(m.group("detail"))
    if named is None:
        raise Unreadable(m.group("detail"))
    others = [n for n in re.findall(r"\b([a-z])\b", named.group("names")) if n != letter]
    if len(others) > 1:
        raise Unreadable(f"{len(others)} constants left open")
    spare = others[0] if others else None
    hits = [could_be(eq, {letter: num(c)}, spare, want) for c in item.choices]
    return verdict(item, hits, f"{want} for one printed value of {letter}")


# ------------------------------------------------ both constants, as a pair

PAIR_STEM = R(r"In the equation above, (?P<a>\w) and (?P<b>\w) are constants\. If the "
              r"equation has (?P<want>infinitely many solutions|no solution), what are "
              r"the values of (?P=a) and (?P=b)\?$")
PAIR = R(r"^(?P<a>\w) = (?P<av>\S+) and (?P<b>\w) = (?P<bv>\S+)$")


def check_pair(item) -> str:
    """Each printed pair goes back into the printed equation; exactly one may
    leave an identity behind."""
    lines = item.stem.split("\n")
    m = PAIR_STEM.search(item.stem)
    if m is None or len(lines) < 2:
        raise Unreadable(item.stem)
    eq = lines[0]
    want = "many" if m.group("want").startswith("infinitely") else "none"
    hits = []
    for c in item.choices:
        p = PAIR.match(plain(c).strip())
        if p is None:
            raise Unreadable(c)
        if {p.group("a"), p.group("b")} != {m.group("a"), m.group("b")}:
            raise Unreadable(f"{c!r} names constants the stem does not")
        env = {p.group("a"): num(p.group("av")), p.group("b"): num(p.group("bv"))}
        hits.append(solution(eq, env)[0] == want)
    return verdict(item, hits, f"{want} for one printed pair")


# ------------------------------------------------ which statements must be true

COND_STEM = R(r"^The equation (?P<lhs>.+?) = (?P<a>\w)\((?P<v>\w) \+ (?P<b>\w)\), where "
              r"(?P=a) and (?P=b) are constants, has no solutions\. Which of the "
              r"following must be true\? (?P<says>.+)$")
COND_LIST = R(r"^I\. (?P<i>.+?) II\. (?P<ii>.+?) III\. (?P<iii>.+)\.$")
COND_SAYS = R(r"^(?P<of>ab|a|b) (?P<rel>=|" + NEQ + r"|!=) (?P<n>\S+)$")
LABEL_SETS = {"I only": {0}, "II only": {1}, "III only": {2},
              "I and II only": {0, 1}, "I and III only": {0, 2},
              "II and III only": {1, 2}, "I, II, and III": {0, 1, 2},
              "None": set(), "None of the above": set()}


def check_conditions(item) -> str:
    """m*v + c = a(v + b) is empty exactly when a = m and ab != c, so a is pinned,
    ab is anything but c, and b is anything but c/m. Each printed statement is
    read against that, and the option that names the true ones must be the key."""
    m = COND_STEM.match(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    var, a_name, b_name = m.group("v"), m.group("a"), m.group("b")
    left = poly(m.group("lhs"))
    if unknowns(m.group("lhs")) != {var}:
        raise AssertionError(f"the two sides are about different unknowns: "
                             f"{m.group('lhs')!r} against {var!r}")
    if len(left) != 2 or left[1] == 0:
        raise Unreadable(f"{m.group('lhs')!r} is not a linear side")
    slope, const = left[1], left[0]
    says = COND_LIST.match(m.group("says"))
    if says is None:
        raise Unreadable(m.group("says"))
    true = []
    for text in (says.group("i"), says.group("ii"), says.group("iii")):
        s = COND_SAYS.match(plain(text).strip())
        if s is None:
            raise Unreadable(text)
        of, rel, n = s.group("of"), s.group("rel"), num(s.group("n"))
        pinned = {a_name: ("is", slope), "ab": ("not", const),
                  b_name: ("not", const / slope)}
        if of not in pinned:
            raise Unreadable(f"{text!r} is about neither constant")
        how, at = pinned[of]
        if how == "is":                       # the quantity can only be `at`
            true.append((n == at) if rel == "=" else (n != at))
        else:                                 # anything but `at`
            true.append(False if rel == "=" else n == at)
    want = {i for i, t in enumerate(true) if t}
    got = []
    for c in item.choices:
        label = plain(c).strip()
        if label not in LABEL_SETS:
            raise Unreadable(f"{c!r} is not a statement set this reader knows")
        got.append(LABEL_SETS[label])
    if len(got) != len({frozenset(g) for g in got}):
        raise AssertionError(f"two options name the same statements: {got}")
    return verdict(item, [g == want for g in got],
                   f"statements {sorted(i + 1 for i in want)} must be true")


# ----------------------------------- the same expression over two denominators

ZERO_STEM = R(r"^If (?P<eq>.+), the value of (?P<inner>.+?) is between which of the "
              r"following pairs of values\?$")
SPAN = R(r"^(?P<lo>\S+) and (?P<hi>\S+)$")


def check_zero_chunk(item) -> str:
    """The equation forces one value for the bracket; exactly one printed range
    may contain it, endpoints included -- a range that ends on the value is a
    second answer a student can argue for."""
    m = ZERO_STEM.match(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    eq = m.group("eq")
    names = eq_unknowns(eq)
    if len(names) != 1:
        raise Unreadable(f"{eq!r} does not have one unknown")
    t = value(m.group("inner"), {names.pop(): solved(eq)})
    spans = []
    for c in item.choices:
        s = SPAN.match(plain(c).strip())
        if s is None:
            raise Unreadable(c)
        spans.append((num(s.group("lo")), num(s.group("hi"))))
    verdict(item, [lo <= t <= hi for lo, hi in spans], "")
    lo, hi = spans[keyed(item)]
    if not lo < t < hi:
        raise AssertionError(f"the keyed range ends on {t}, the value it should contain")
    return f"the bracket is {t}"


# ---------------------------------------------------- an equivalent equation

EQUIV_STEM = R(r"^Which of the following is equivalent to (?P<eq>.+)\?$")


def check_equivalent(item) -> str:
    """Equivalent equations are the ones with the same solution set, so this is
    the template where two options can both be right by definition."""
    m = EQUIV_STEM.match(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    want = solution(m.group("eq"))
    hits = [solution(c) == want for c in item.choices]
    return verdict(item, hits, f"solution set {want[0]}")


# --------------------------------------------- which equation models the words

N = r"[\d,]+(?:\.\d+)?"

MODEL_STEMS = [
    ("phrase", R(rf"^(?P<add>{N}) more than (?P<mult>{N}) times a number (?P<v>\w) is "
                 rf"equal to (?P<total>{N})\. Which equation represents this "
                 rf"situation\?$")),
    ("base_after", R(rf"^The cost to rent .+? from a certain company is \$(?P<base>{N}) "
                     rf"for the first (?P<hrs>{N}) hours and an additional "
                     rf"\$(?P<rate>{N}) per hour for each hour after the first "
                     rf"(?P<hrs2>{N}) hours\. If the total cost to rent .+? from the "
                     rf"company for (?P<v>\w) hours, where (?P=v) > (?P<hrs3>{N}), is "
                     rf"\$(?P<total>{N}), which equation represents this situation\?$")),
    ("fuel", R(rf"^(?P<who>\w+) drives an average of (?P<miles>{N}) miles each week\. "
               rf"(?P=who)'s car can travel an average of (?P<mpg>{N}) miles per gallon "
               rf"of gasoline\. (?P=who) would like to reduce the weekly expenditure on "
               rf"gasoline by \$(?P<cut>{N})\. Assuming gasoline costs \$(?P<cost>{N}) "
               rf"per gallon, which equation can (?P=who) use to determine how many "
               rf"fewer average miles, (?P<v>\w), should be driven each week\?$")),
    ("unit_profit", R(rf"^A certain (?P<thing>.+?) costs a company \$(?P<make>{N}) to "
                      rf"make\. The (?P=thing) is sold by a salesperson who earns a "
                      rf"commission that is equal to (?P<comm>{N})% of the sales price "
                      rf"of the (?P=thing)\. .+? If the sales price of the (?P=thing) is "
                      rf"\$(?P<price>{N}), which of the following equations gives the "
                      rf"number of units, (?P<v>\w), of the (?P=thing) the company sold "
                      rf"to make a profit of \$(?P<total>{N})\?$")),
]

MIX_STEMS = [
    R(rf"^Each side of an? (?P<total>{N})-sided \w+ has one of three lengths\. The "
      rf"number of sides with length {N} centimeters \(cm\) is (?P<mult>{N}) times the "
      rf"number of sides (?P<v>\w) with length {N} cm\. There are (?P<fixed>{N}) sides "
      rf"with length {N} cm\. Which equation must be true for the value of (?P=v)\?$"),
    R(rf"^A (?P<maker>[\w ]+?) makes {N}-inch, {N}-inch, and {N}-inch (?P<thing>.+?)\. "
      rf"During a certain day, the number of {N}-inch (?P=thing) that the (?P=maker) "
      rf"makes is (?P<mult>{N}) times the number (?P<v>\w) of {N}-inch (?P=thing) it "
      rf"makes, and the number of {N}-inch (?P=thing) it makes is (?P<fixed>{N})\. "
      rf"During this day, the (?P=maker) makes (?P<total>{N}) (?P=thing) total\. Which "
      rf"equation represents this situation\?$"),
]


def model_target(stem: str) -> tuple:
    """(variable, the value the words force) for a 'which equation' stem."""
    for shape, pat in MODEL_STEMS:
        m = pat.match(stem)
        if m is None:
            continue
        g = {k: num(v) for k, v in m.groupdict().items()
             if v is not None and k not in ("v", "who", "thing")}
        v = m.group("v")
        if shape == "phrase":
            return v, (g["total"] - g["add"]) / g["mult"]
        if shape == "base_after":
            if not g["hrs"] == g["hrs2"] == g["hrs3"]:
                raise AssertionError("the stem names two different opening periods")
            return v, g["hrs"] + (g["total"] - g["base"]) / g["rate"]
        if shape == "fuel":
            return v, g["cut"] * g["mpg"] / g["cost"]
        each = g["price"] * (1 - g["comm"] / 100) - g["make"]
        if each <= 0:
            raise AssertionError("the stem's product loses money on every unit")
        return v, g["total"] / each
    for pat in MIX_STEMS:
        m = pat.match(stem)
        if m is None:
            continue
        g = {k: num(m.group(k)) for k in ("total", "mult", "fixed")}
        return m.group("v"), (g["total"] - g["fixed"]) / (g["mult"] + 1)
    raise Unreadable(f"no reader for {stem!r}")


def check_model(item) -> str:
    """Two equations that model the same situation are the same equation, however
    differently they print, so each option is decided by solving it -- never by
    comparing its text with the key's."""
    var, target = model_target(item.stem)
    hits = []
    for c in item.choices:
        if eq_unknowns(c) != {var}:
            hits.append(False)
            continue
        hits.append(solution(c) == ("one", target))
    return verdict(item, hits, f"{var} = {target}")


# ------------------------------------------ an expression in terms of a variable

EXPR_STEMS = [
    ("unit_rate", R(rf"^One pound of (?P<thing>.+?) costs \$(?P<price>{N})\. At this "
                    rf"rate, how many dollars will (?P<v>\w) pounds of (?P=thing) "
                    rf"cost\?$")),
    ("more_than_times", R(rf"^(?P<a>\w+) has (?P<v>\w) (?P<thing>.+?)\. (?P<b>\w+) has "
                          rf"(?P<add>{N}) more than (?P<times>twice|{N} times) the "
                          rf"number of (?P=thing) that (?P=a) has\. In terms of (?P=v), "
                          rf"how many (?P=thing) does (?P=b) have\?$")),
    ("perimeter", R(rf"^The width of a rectangular (?P<thing>.+?) is (?P<v>\w) feet\. "
                    rf"The length of the (?P<short>.+?) is (?P<d>{N}) feet longer than "
                    rf"its width\. Which of the following expresses the perimeter, in "
                    rf"feet, of the (?P=thing) in terms of (?P=v)\?$")),
    ("two_kinds", R(rf"^A science teacher is preparing the (?P<n>{N}) stations of a "
                    rf"science laboratory\. .+? Experiment A requires (?P<p>{N}) "
                    rf"(?P<unit>.+?), and Experiment B requires (?P<q>{N}) (?P=unit)\. "
                    rf"If (?P<v>\w) is the number of stations that will be set up for "
                    rf"Experiment A and the remaining stations will be set up for "
                    rf"Experiment B, which of the following expressions represents the "
                    rf"total number of (?P=unit) required\?$")),
]


def check_expression(item) -> str:
    """The option is right when it is the same function of the variable as the
    words describe -- read as a polynomial, so 3n + 6 and 6 + 3n are one answer
    and n^2 + 18 is not."""
    for shape, pat in EXPR_STEMS:
        m = pat.match(item.stem)
        if m is None:
            continue
        v = m.group("v")
        if shape == "unit_rate":
            want = (Q(0), num(m.group("price")))
        elif shape == "more_than_times":
            t = m.group("times")
            mult = Q(2) if t == "twice" else num(t.split()[0])
            want = (num(m.group("add")), mult)
        elif shape == "perimeter":
            want = (2 * num(m.group("d")), Q(4))
        else:
            p, q, n = (num(m.group(k)) for k in ("p", "q", "n"))
            want = (q * n, p - q)
        if want[1] == 0:
            raise Unreadable(f"{item.stem!r} describes no rate to check")
        hits = []
        for c in item.choices:
            try:
                got = poly(c)
            except NotPolynomial:
                hits.append(False)           # 2/c is readable, and is not 2c
                continue
            hits.append(unknowns(c) == {v} and p_trim(list(got)) == p_trim(list(want)))
        return verdict(item, hits, f"the expression {want[1]}{v} + {want[0]}")
    raise Unreadable(f"no reader for {item.stem!r}")


# ------------------------------------------- what one coefficient means in words

GROWTH_STEM = R(rf"^(?P<eq>.+?) A (?P<thing>.+?) had a height of (?P<start>{N}) feet "
                rf"when it was planted\. The equation above can be used to find how "
                rf"many years (?P<v>\w) it took the (?P=thing) to reach a height of "
                rf"(?P<final>{N}) feet\. Which of the following is the best "
                rf"interpretation of the number (?P<n>{N}) in this context\?$")
GROWTH_SAYS = [
    (R(r"^The average number of feet that the (?P<thing>.+?) grew per year$"), "rate"),
    (R(r"^The number of years it took the (?P<thing>.+?) to double its height$"),
     "double"),
    (R(r"^The height, in feet, of the (?P<thing>.+?) when the (?P=thing) was 1 year "
       r"old$"), "at_one"),
    (R(rf"^The average number of years it takes similar (?P<thing>.+?)s to grow "
       rf"(?P<f>{N}) feet$"), "to_grow"),
]

REVENUE_STEM = R(r"^A company that creates and sells (?P<thing>.+?) calculates its "
                 r"monthly profit, in dollars, by subtracting its fixed monthly costs, "
                 r"in dollars, from its monthly sales revenue, in dollars\. The equation "
                 r"(?P<eq>.+?) represents this situation for a month where (?P<v>\w) "
                 r"(?P=thing) are created and sold\. Which statement is the best "
                 r"interpretation of (?P<term>.+?) in this context\?$")
REVENUE_SAYS = [
    (R(r"^The monthly sales revenue, in dollars, from each (?P<one>.+?) sold$"),
     ("revenue", "each")),
    (R(r"^The monthly cost, in dollars, of creating each (?P<one>.+)$"),
     ("cost", "each")),
    (R(r"^The monthly sales revenue, in dollars, from selling (?P<v>\w) (?P<thing>.+)$"),
     ("revenue", "all")),
    (R(r"^The monthly cost, in dollars, of creating (?P<v>\w) (?P<thing>.+)$"),
     ("cost", "all")),
]


def check_interpret(item) -> str:
    """A sentence is a claim about a number, so it can be evaluated. A distractor
    that happens to be a true claim about this model is a second right answer --
    the same shape of defect as a second supported conclusion."""
    m = GROWTH_STEM.match(item.stem)
    if m is not None:
        thing, want = m.group("thing"), num(m.group("n"))
        d = gathered(m.group("eq"))
        if len(d) != 2:
            raise Unreadable(f"{m.group('eq')!r} is not a linear equation")
        rate, start, final = d[1], num(m.group("start")), num(m.group("final"))
        if rate != want:
            raise AssertionError(f"the stem asks about {want}, but the equation's rate "
                                 f"is {rate}")
        if start - final != d[0]:
            raise AssertionError(f"the printed equation does not say {start} feet grows "
                                 f"to {final} feet")
        hits = []
        for c in item.choices:
            said = None
            for pat, kind in GROWTH_SAYS:
                s = pat.match(plain(c).strip())
                if s is None:
                    continue
                if s.group("thing") != thing:
                    raise Unreadable(f"{c!r} is about a {s.group('thing')}")
                said = {"rate": rate, "double": start / rate,
                        "at_one": start + rate}.get(kind)
                if kind == "to_grow":
                    said = num(s.group("f")) / rate
                break
            if said is None:
                raise Unreadable(f"{c!r} is not a claim this reader knows")
            hits.append(said == want)
        return verdict(item, hits, f"the number {want} is the rate")

    m = REVENUE_STEM.match(item.stem)
    if m is None:
        raise Unreadable(f"no reader for {item.stem!r}")
    var, term = m.group("v"), m.group("term")
    lhs, rhs = m.group("eq").split("=")
    rate = poly(term)
    if len(poly(lhs)) != 1:
        raise AssertionError("the profit side of the equation is not a number")
    if len(rate) != 2 or rate[0] != 0 or unknowns(term) != {var}:
        raise AssertionError(f"{term!r} is not a rate times {var}")
    fixed = p_sub(poly(rhs), rate)
    if len(fixed) != 1 or fixed[0] >= 0:
        raise AssertionError(f"the equation does not subtract a fixed cost from {term!r}")
    hits = []
    for c in item.choices:
        said = None
        for pat, kind in REVENUE_SAYS:
            s = pat.match(plain(c).strip())
            if s is None:
                continue
            if "v" in s.groupdict() and s.group("v") != var:
                raise Unreadable(f"{c!r} is about {s.group('v')!r}, not {var!r}")
            said = kind
            break
        if said is None:
            raise Unreadable(f"{c!r} is not a claim this reader knows")
        hits.append(said == ("revenue", "all"))
    return verdict(item, hits, f"{term} is revenue across all {var}")


# ------------------------------------------- two discounts, back to the original

PERCENT_STEM = R(rf"purchased the (?P<street>[\w ]+?) property and received a "
                 rf"(?P<d1>{N})% discount off the original price along with an "
                 rf"additional (?P<d2>{N})% off the discounted price for purchasing the "
                 rf"property in cash\. Which of the following best approximates the "
                 rf"original price, in dollars, of the (?P=street) property\?$")


def check_percent(item) -> str:
    """'Best approximates' is decided by distance, and two options can be equally
    close -- which the gate, comparing only with the key, cannot see."""
    m = PERCENT_STEM.search(item.stem)
    if m is None:
        raise Unreadable(f"no reader for {item.stem!r}")
    rows = [r for r in (item.table or []) if r[0] == m.group("street")]
    if len(rows) != 1:
        raise AssertionError(f"{m.group('street')!r} is not one row of the table")
    paid = num(rows[0][1])
    left = (1 - num(m.group("d1")) / 100) * (1 - num(m.group("d2")) / 100)
    if left <= 0:
        raise AssertionError("the two discounts leave nothing to pay")
    want = paid / left
    gaps = [abs(num(c) - want) for c in item.choices]
    return verdict(item, [g == min(gaps) for g in gaps], f"about {float(want):,.0f}")


# ------------------------------------------------- a sentence to solve outright

CONTEXT_SCENES = [
    ("membership", R(rf"^A (?P<place>[\w ]+) charges its members a onetime "
                     rf"\$(?P<fee>{N}) enrollment fee and a membership fee of "
                     rf"\$(?P<rate>{N}) per "
                     rf"month\. .+? after how many months will a member have been "
                     rf"charged a total of \$(?P<total>{N}) at the (?P=place)\?$"),
     lambda g: (g["total"] - g["fee"]) / g["rate"]),
    ("books", R(rf"^A \w+ has (?P<total>{N}) (?P<thing>\w+) to distribute to a group of "
                rf"children\. If he gives each child (?P<each>{N}) (?P=thing), he will "
                rf"have (?P<left>{N}) (?P=thing) left over\. How many children are in "
                rf"the group\?$"),
     lambda g: (g["total"] - g["left"]) / g["each"]),
    ("coupon", R(rf"^(?P<who>\w+) bought (?P<n>{N}) (?P<thing>[\w ]+) that were each the "
                 rf"same price\. (?P=who) used a coupon for \$(?P<off>{N}) off the "
                 rf"entire purchase\. The cost for the entire purchase after using the "
                 rf"coupon was \$(?P<total>{N})\. What was the original price, in "
                 rf"dollars, for 1 [\w ]+\?$"),
     lambda g: (g["total"] + g["off"]) / g["n"]),
    ("candle", R(rf"^A candle is made of (?P<start>{N}) ounces of wax\. When the candle "
                 rf"is burning, the amount of wax in the candle decreases by 1 ounce "
                 rf"every (?P<hours>{N}) hours\. If (?P<left>{N}) ounces of wax remain "
                 rf"in this candle, for how many hours has it been burning\?$"),
     lambda g: (g["start"] - g["left"]) * g["hours"]),
    ("plant", R(rf"^An agricultural scientist .+? for the next (?P<days>{N}) days\. The "
                rf"scientist found that the height of the plant increased by an average "
                rf"of (?P<rate>{N}) centimeters per day for the (?P<days2>{N}) days\. If "
                rf"the height of the plant on the last day of the study was "
                rf"(?P<total>{N}) centimeters, what was the height, in centimeters, of "
                rf"the \w+ plant at the beginning of the study\?$"),
     lambda g: g["total"] - g["rate"] * g["days"]),
    ("museum", R(rf"^A [\w ]+ rents (?P<thing>[\w ]+) to visitors\. The [\w ]+ earns "
                 rf"revenue of \$(?P<per>{N}) for each [\w ]+ rented for the day\. On "
                 rf"\w+, the [\w ]+ earned \$(?P<profit>{N}) in profit from renting "
                 rf"(?P=thing) after paying daily expenses of \$(?P<costs>{N})\. How "
                 rf"many (?P=thing) did the [\w ]+ rent on \w+\? \(profit = total "
                 rf"revenue [-−] total expenses\)\.$"),
     lambda g: (g["profit"] + g["costs"]) / g["per"]),
    ("overtime", R(rf"^(?P<who>\w+)'s regular wage at her job is p dollars per hour for "
                   rf"the first (?P<base>{N}) hours of work in a day plus (?P<rate>{N}) "
                   rf"times her regular hourly wage for work in excess of (?P<base2>{N}) "
                   rf"hours that day\. On a given day, (?P=who) worked for "
                   rf"(?P<worked>{N}) hours, and her total earnings for that day were "
                   rf"\$(?P<total>{N})\. What is (?P=who)'s regular hourly wage\?$"),
     lambda g: g["total"] / (g["base"] + g["rate"] * (g["worked"] - g["base"]))),
    ("auger", R(rf"^\w+ used a tool called an auger to remove (?P<crop>\w+) from a "
                rf"storage bin at a constant rate\. The bin contained (?P<start>{N}) "
                rf"bushels of (?P=crop) when \w+ began to use the auger\. After "
                rf"(?P<t1>{N}) hours of using the auger, (?P<mid>{N}) bushels of "
                rf"(?P=crop) remained in the bin\. If the auger continues to remove "
                rf"(?P=crop) at this rate, what is the total number of hours \w+ will "
                rf"have been using the auger when (?P<left>{N}) bushels of (?P=crop) "
                rf"remain in the bin\?$"),
     lambda g: (g["start"] - g["left"]) * g["t1"] / (g["start"] - g["mid"])),
    ("flags", R(rf"^A [\w ]+ used a total of (?P<total>{N}) flags that were either "
                rf"(?P<c1>\w+) or (?P<c2>\w+) for [\w ]+\. The \w+ used (?P<one>{N}) "
                rf"(?P=c1) flags\. How many (?P=c2) flags were used\?$"),
     lambda g: g["total"] - g["one"]),
    ("isosceles", R(rf"^The perimeter of an isosceles triangle is (?P<perim>{N}) "
                    rf"inches\. Each of the two congruent sides of the triangle has a "
                    rf"length of "
                    rf"(?P<leg>{N}) inches\. What is the length, in inches, of the third "
                    rf"side\?$"),
     lambda g: g["perim"] - 2 * g["leg"]),
]


def check_context_solve(item) -> str:
    """The sentence, not the engine, says what the answer is."""
    for name, pat, fn in CONTEXT_SCENES:
        m = pat.match(item.stem)
        if m is None:
            continue
        g = {}
        for k, v in m.groupdict().items():
            if v is None or k in ("place", "thing", "who", "crop", "c1", "c2"):
                continue
            g[k] = num(v)
        if name == "plant" and g["days"] != g["days2"]:
            raise AssertionError("the stem names two different study lengths")
        if name == "overtime" and g["base"] != g["base2"]:
            raise AssertionError("the stem names two different regular days")
        want = fn(g)
        return verdict(item, [num(c) == want for c in item.choices], f"{name}: {want}")
    raise Unreadable(f"no reader for {item.stem!r}")


# ------------------------------------- math wave m1: the new templates' readers

RATE_EQ = R(rf"(?P<r>{N})(?P<v>[a-z]) \+ (?P<s>{N}) = (?P<f>{N})")
RATE_ASK = R(rf"(?:interpretation of (?:the number )?|what the number |does the number )"
             rf"(?P<n>{N})")
PERIOD = r"(?:week|minute|hour|day|month)"


def _mentions(text: str, value: Q) -> int:
    """How often a whole number is printed as a number of its own in the text."""
    v = str(value.numerator) if value.denominator == 1 else None
    if v is None:
        return 0
    return len(re.findall(rf"(?<![\d.]){v}(?![\d]|\.\d)", text))


def check_interpret_rate(item) -> str:
    """start + rate*periods = final. Each sentence claims the asked number is one
    of four quantities, and each quantity is worked out from the printed
    equation: the rate, the periods to double the start, the amount after one
    period, the periods to reach the final amount from nothing. Exactly one of
    those claims may come out equal to the asked number."""
    text = plain(item.stem)
    m = RATE_EQ.search(text)
    ask = RATE_ASK.search(text)
    if m is None or ask is None:
        raise Unreadable(f"no reader for {item.stem!r}")
    rate, start, final = num(m.group("r")), num(m.group("s")), num(m.group("f"))
    want = num(ask.group("n"))
    if rate != want:
        raise AssertionError(f"the stem asks about {want}, but the equation's rate is "
                             f"{rate}")
    if (final - start) / rate <= 0 or ((final - start) / rate).denominator != 1:
        raise AssertionError("the equation does not reach the final amount in whole "
                             "periods")
    prose = text.replace(m.group(0), " ")
    for what, v in (("starting", start), ("final", final)):
        if _mentions(prose, v) < 1:
            raise AssertionError(f"the {what} amount {v} is in the equation but not in "
                                 f"the words")
    hits, kinds = [], []
    for c in item.choices:
        t = plain(c).strip()
        if "double" in t:
            kind, said = "double", start / rate
        elif re.search(rf"\bafter 1 {PERIOD}\b", t):
            kind, said = "at_one", start + rate
        elif "would take" in t:
            got = re.findall(rf"\$?({N})", t)
            if len(got) != 1 or num(got[0]) != final:
                raise AssertionError(f"{c!r} names an amount the stem does not reach")
            kind, said = "to_final", final / rate
        elif re.search(rf"\beach {PERIOD}\b", t):
            kind, said = "rate", rate
        else:
            raise Unreadable(f"{c!r} is not a claim this reader knows")
        kinds.append(kind)
        hits.append(said == want)
    if len(set(kinds)) != 4:
        raise AssertionError(f"two options make the same kind of claim: {kinds}")
    return verdict(item, hits, f"the number {want} is the rate")


PROFIT_EQ = R(rf"(?P<eq>{N} = {N}[a-z] - {N}|{N}[a-z] - {N} = {N})")
TERM_ASK = R(rf"(?:interpretation of|describes what) (?P<t>{N}[a-z]) ")


def check_interpret_revenue(item) -> str:
    """profit = price*v - costs. The asked term must be the price times v in the
    printed equation; the only true sentence about it is the revenue from all v
    units, not one unit and not a cost."""
    text = plain(item.stem)
    m, ask = PROFIT_EQ.search(text), TERM_ASK.search(text)
    if m is None or ask is None:
        raise Unreadable(f"no reader for {item.stem!r}")
    term = ask.group("t")
    var = term[-1]
    lhs, rhs = m.group("eq").split("=")
    sides = [poly(lhs), poly(rhs)]
    model = [s_ for s_ in sides if len(s_) == 2]
    if len(model) != 1:
        raise AssertionError("exactly one side of the equation should hold the unknown")
    rate = poly(term)
    if len(rate) != 2 or rate[0] != 0 or unknowns(term) != {var}:
        raise AssertionError(f"{term!r} is not a rate times {var}")
    if model[0][1] != rate[1]:
        raise AssertionError(f"{term!r} is not the term printed in the equation")
    if model[0][0] >= 0:
        raise AssertionError("the equation does not subtract a fixed cost")
    profit = [s_ for s_ in sides if len(s_) == 1][0][0]
    if profit <= 0:
        raise AssertionError("the profit is not positive")
    hits, kinds = [], []
    for c in item.choices:
        t = plain(c).strip()
        what = ("revenue" if "revenue" in t and "cost" not in t else
                "cost" if "cost" in t and "revenue" not in t else None)
        scope = ("each" if re.search(r"\beach\b", t) else
                 "all" if re.search(rf"\b{var}\b", t) else None)
        if what is None or scope is None:
            raise Unreadable(f"{c!r} is not a claim this reader knows")
        kinds.append((what, scope))
        hits.append((what, scope) == ("revenue", "all"))
    if len(set(kinds)) != 4:
        raise AssertionError(f"two options make the same kind of claim: {kinds}")
    return verdict(item, hits, f"{term} is revenue across all {var}")


EASY_CONTEXTS = [
    R(rf"^A club ordered (?P<total>{N}) T-shirts for its members, and each shirt was "
      rf"either (?P<c1>\w+) or (?P<c2>\w+)\. Of the shirts ordered, (?P<part>{N}) were "
      rf"(?P=c1)\. How many (?P=c2) shirts did the club order\?$"),
    R(rf"^A city bus had (?P<part>{N}) passengers when it left a station\. At the next "
      rf"stop, some passengers got on the bus and no passengers got off\. The bus then "
      rf"had (?P<total>{N}) passengers\. How many passengers got on the bus at that "
      rf"stop\?$"),
    R(rf"^A hiking trail is (?P<total>{N}) kilometers \(km\) long\. A hiker has already "
      rf"walked (?P<part>{N}) km of the trail\. How many more kilometers must the hiker "
      rf"walk to finish the trail\?$"),
    R(rf"^(?P<who>\w+) wants to buy a bicycle that costs \$(?P<total>{N})\. So far, "
      rf"(?P=who) has saved \$(?P<part>{N})\. How many more dollars does (?P=who) need "
      rf"to save to buy the bicycle\?$"),
    R(rf"^A basketball team scored (?P<total>{N}) points in a game\. The team scored "
      rf"(?P<part>{N}) points in the first half of the game\. How many points did the "
      rf"team score in the second half\?$"),
    R(rf"^A weather station recorded a total of (?P<total>{N}) millimeters \(mm\) of "
      rf"rain over two days\. On the first day, the station recorded (?P<part>{N}) mm of "
      rf"rain\. How many millimeters of rain did the station record on the second "
      rf"day\?$"),
    R(rf"^A community garden received a donation of (?P<total>{N}) seed packets\. The "
      rf"gardeners planted the seeds from (?P<part>{N}) of the packets in the spring and "
      rf"saved the rest for the fall\. How many seed packets did the gardeners save for "
      rf"the fall\?$"),
    R(rf"^A total of (?P<total>{N}) people contributed to a charity event as either a "
      rf"donor or a volunteer\. (?P<part>{N}) people contributed as a donor\. How many "
      rf"people contributed as a volunteer\?$"),
    R(rf"^An office printer prints (?P<rate>{N}) pages per minute\. At this rate, how "
      rf"many minutes will it take the printer to print (?P<total>{N}) pages\?$"),
    R(rf"^Tickets to a school concert cost \$(?P<rate>{N}) each\. (?P<who>\w+) paid "
      rf"\$(?P<total>{N}) for tickets to the concert\. How many tickets did (?P=who) "
      rf"buy\?$"),
    R(rf"^A food bank volunteer packed (?P<total>{N}) cans of soup into boxes\. Each box "
      rf"holds (?P<rate>{N}) cans, and every box the volunteer packed was full\. How many "
      rf"boxes did the volunteer pack\?$"),
    R(rf"^A cyclist rides at a constant speed of (?P<rate>{N}) miles per hour\. How many "
      rf"hours will it take the cyclist to ride (?P<total>{N}) miles\?$"),
    R(rf"^One lap around a running track is (?P<rate>{N}) meters\. How many laps must a "
      rf"runner complete to run a total of (?P<total>{N}) meters\?$"),
    R(rf"^A gardener planted (?P<total>{N}) tulip bulbs in rows, with (?P<rate>{N}) "
      rf"bulbs in each row\. How many rows of tulip bulbs did the gardener plant\?$"),
]


def check_context_easy(item) -> str:
    """A part of a whole, or a number of equal groups: the words say which."""
    for pat in EASY_CONTEXTS:
        m = pat.match(item.stem)
        if m is None:
            continue
        g = {k: num(v) for k, v in m.groupdict().items() if k in ("total", "part", "rate")}
        want = g["total"] - g["part"] if "part" in g else g["total"] / g["rate"]
        if want <= 0 or want.denominator != 1:
            raise AssertionError(f"the words give {want}, which is not a count")
        return verdict(item, [num(c) == want for c in item.choices], f"{want}")
    raise Unreadable(f"no reader for {item.stem!r}")


EASY_MODELS = [
    (R(rf"^(?P<a>{N}) times a number (?P<v>\w) is equal to (?P<t>{N})\. Which equation "
       rf"represents this situation\?$"), lambda a, t: t / a),
    (R(rf"^(?P<a>{N}) more than a number (?P<v>\w) is (?P<t>{N})\. Which equation "
       rf"represents this situation\?$"), lambda a, t: t - a),
    (R(rf"^(?P<a>{N}) less than a number (?P<v>\w) is (?P<t>{N})\. Which equation "
       rf"represents this situation\?$"), lambda a, t: t + a),
    (R(rf"^Each ticket to a science museum costs \$(?P<a>{N})\. \w+ spent a total of "
       rf"\$(?P<t>{N}) on (?P<v>\w) tickets to the museum\. Which equation represents "
       rf"this situation\?$"), lambda a, t: t / a),
    (R(rf"^A teacher has (?P<v>\w) boxes of pencils\. Each box holds (?P<a>{N}) pencils, "
       rf"and the teacher has (?P<t>{N}) pencils in all\. Which equation represents this "
       rf"situation\?$"), lambda a, t: t / a),
]


def check_model_easy(item) -> str:
    """Each option is solved; only the one the sentence forces may hold."""
    for pat, fn in EASY_MODELS:
        m = pat.match(item.stem)
        if m is None:
            continue
        var, target = m.group("v"), fn(num(m.group("a")), num(m.group("t")))
        hits = [eq_unknowns(c) == {var} and solution(c) == ("one", target)
                for c in item.choices]
        return verdict(item, hits, f"{var} = {target}")
    raise Unreadable(f"no reader for {item.stem!r}")


# ----------------------------- math wave m1 C2: readers for the Bluebook new kinds

TIMES = R(rf"(?:(?P<twice>twice)|(?P<m>{N}) times) as many")
MORE = R(rf"(?P<d>{N}) more ")


def check_times_more(item) -> str:
    """m times as many and d more: the smaller amount is d/(m - 1)."""
    t, mo = TIMES.findall(item.stem), MORE.findall(item.stem)
    if len(t) != 1 or len(mo) != 1:
        raise Unreadable(f"no reader for {item.stem!r}")
    m = Q(2) if t[0][0] else num(t[0][1])
    want = num(mo[0]) / (m - 1)
    return verdict(item, [num(c) == want for c in item.choices], f"{want}")


NOSOL_GIVEN = R(r"^(?P<eq>.+) In the given equation, (?P<letter>\w) is a constant\. The "
                r"equation has no solution\. What is the value of (?P=letter) ?\?$")


def check_no_solution_given(item) -> str:
    """Each printed value is put back into the printed equation; only one may
    leave it with no solution."""
    m = NOSOL_GIVEN.match(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    eq, letter = m.group("eq"), m.group("letter")
    hits = [could_be(eq, {letter: num(c)}, None, "none") for c in item.choices]
    return verdict(item, hits, f"no solution for one printed value of {letter}")


SAME_STEM = R(r"^(?P<eq>.+) Which equation has the same solution as the given "
              r"equation\?$")


def check_same_solution(item) -> str:
    """Same solution is the property itself, so every option is solved."""
    m = SAME_STEM.match(item.stem)
    if m is None:
        raise Unreadable(item.stem)
    want = solution(m.group("eq"))
    return verdict(item, [solution(c) == want for c in item.choices],
                   f"solution set {want}")


DECREASES = [
    (R(rf"inventory starts with (?P<s>{N}) paper cups, and the manager estimates that "
       rf"(?P<r>{N}) of these paper cups are used each day\. .+ will the supply of paper "
       rf"cups reach (?P<l>{N})\?$"), False),
    (R(rf"^An office has (?P<s>{N}) sheets of printer paper\. The office uses about "
       rf"(?P<r>{N}) sheets each day\. .+ will the office have (?P<l>{N}) sheets of "
       rf"printer paper left\?$"), False),
    (R(rf"^At the start of winter, a farm had (?P<s>{N}) bales of hay\. The farmer feeds "
       rf"(?P<r>{N}) bales of hay to the cattle each day\. .+ will the farm have "
       rf"(?P<l>{N}) bales of hay\?$"), False),
    (R(rf"^A generator starts with (?P<s>{N}) gallons of fuel in its tank and uses "
       rf"(?P<r>{N}) gallons of fuel each hour while it runs\. After how many hours of "
       rf"running will (?P<l>{N}) gallons of fuel remain in the tank\?$"), False),
    (R(rf"^A bowl contains (?P<s>{N}) ounces of water\. .+ decreases by 1 ounce every "
       rf"(?P<r>{N}) days\. If (?P<l>{N}) ounces of water remain in this bowl, for how "
       rf"many days has it been uncovered\?$"), True),
    (R(rf"^A block of ice packed in a cooler weighs (?P<s>{N}) pounds\. .+ decreases by "
       rf"1 pound every (?P<r>{N}) hours\. If the block now weighs (?P<l>{N}) pounds, for "
       rf"how many hours has it been melting\?$"), True),
    (R(rf"^A rain barrel held (?P<s>{N}) gallons of water .+ loses 1 gallon of water "
       rf"every (?P<r>{N}) hours\. If (?P<l>{N}) gallons of water are left in the "
       rf"barrel, for how many hours has the barrel been leaking\?$"), True),
]


def check_decrease(item) -> str:
    for pat, every in DECREASES:
        m = pat.search(item.stem)
        if m is None:
            continue
        s_, r_, l_ = (num(m.group(k)) for k in ("s", "r", "l"))
        want = (s_ - l_) * r_ if every else (s_ - l_) / r_
        return verdict(item, [num(c) == want for c in item.choices], f"{want}")
    raise Unreadable(f"no reader for {item.stem!r}")


FIXED_RATES = [
    R(rf"paid \$(?P<f>{N}) for the box of cereal and \$(?P<r>{N}) per pound for the "
      rf"strawberries\. If \w+ paid a total of \$(?P<t>{N}) .+ to find (?P<v>\w), the "
      rf"number of pounds"),
    R(rf"paid a total of \$(?P<t>{N}) for a [\w ]+ by making a down payment of "
      rf"\$(?P<f>{N}) plus (?P<v>\w) monthly payments of \$(?P<r>{N}) each\."),
    R(rf"^A taxi ride costs \$(?P<f>{N}) plus \$(?P<r>{N}) for each mile driven\. \w+'s "
      rf"taxi ride cost a total of \$(?P<t>{N})\. .+ to find (?P<v>\w), the number of "
      rf"miles"),
    R(rf"^A parking garage charges \$(?P<f>{N}) to enter plus \$(?P<r>{N}) for each "
      rf"hour a car is parked\. \w+ paid \$(?P<t>{N}) to park in the garage\. Which "
      rf"equation represents this situation, where (?P<v>\w) is the number of hours"),
    R(rf"^A plumber charges a fee of \$(?P<f>{N}) for each visit plus \$(?P<r>{N}) per "
      rf"hour of work\. The plumber's bill for one visit was \$(?P<t>{N})\. .+ to find "
      rf"(?P<v>\w), the number of hours"),
]


def check_fixed_rate(item) -> str:
    """fixed + rate*v = total: only the equation with that solution is right."""
    for pat in FIXED_RATES:
        m = pat.search(item.stem)
        if m is None:
            continue
        var = m.group("v")
        want = (num(m.group("t")) - num(m.group("f"))) / num(m.group("r"))
        hits = [eq_unknowns(c) == {var} and solution(c) == ("one", want)
                for c in item.choices]
        return verdict(item, hits, f"{var} = {want}")
    raise Unreadable(f"no reader for {item.stem!r}")


COMBINED = R(rf"(?P<a>{N}) more than (?P<m>{N}) times")
COMBINED_TOTAL = [R(rf"completed (?P<t>{N}) sales\."), R(rf"read (?P<t>{N}) books in"),
                  R(rf"sold (?P<t>{N}) muffins"), R(rf"had (?P<t>{N}) visitors")]


def check_combined(item) -> str:
    """x + (m*x + a) = total: the smaller amount is (total - a)/(m + 1)."""
    m = COMBINED.search(item.stem)
    tot = [t.search(item.stem) for t in COMBINED_TOTAL]
    tot = [t for t in tot if t]
    if m is None or len(tot) != 1:
        raise Unreadable(f"no reader for {item.stem!r}")
    want = (num(tot[0].group("t")) - num(m.group("a"))) / (num(m.group("m")) + 1)
    return verdict(item, [num(c) == want for c in item.choices], f"{want}")


TWO_ITEMS = [
    R(rf"for \$(?P<t>{N})\. Each package of party hats cost \$(?P<p1>{N}), and each "
      rf"cupcake cost \$(?P<p2>{N})\. If \w+ bought (?P<n1>{N}) packages"),
    R(rf"spent \$(?P<t>{N}) on notebooks and pens for a class\. Each notebook cost "
      rf"\$(?P<p1>{N}), and each pen cost \$(?P<p2>{N})\. If \w+ bought (?P<n1>{N}) "
      rf"notebooks"),
    R(rf"bought (?P<n1>{N}) bags of soil and some flower plants and spent \$(?P<t>{N}) "
      rf"in all\. Each bag of soil cost \$(?P<p1>{N}), and each flower plant cost "
      rf"\$(?P<p2>{N})\."),
    R(rf"spent \$(?P<t>{N}) on snacks for a team\. The coach bought (?P<n1>{N}) boxes "
      rf"of granola bars for \$(?P<p1>{N}) each and spent the rest on bottles of water "
      rf"that cost \$(?P<p2>{N}) each\."),
]


def check_two_items(item) -> str:
    for pat in TWO_ITEMS:
        m = pat.search(item.stem)
        if m is None:
            continue
        g = {k: num(v) for k, v in m.groupdict().items()}
        want = (g["t"] - g["p1"] * g["n1"]) / g["p2"]
        return verdict(item, [num(c) == want for c in item.choices], f"{want}")
    raise Unreadable(f"no reader for {item.stem!r}")


# ------------------------------------------------ math wave m2: the hard tier

def check_rate_readings(item) -> str:
    """A start, a reading some time later, and a target. The stem prints the
    four numbers in that order whatever the situation, so they are read off
    the page in order, the rate is found from the first two readings, and the
    asked time is solved for."""
    found = [num(t) for t in re.findall(r"\$?\d[\d,]*", plain(item.stem))]
    if len(found) != 4:
        raise Unreadable(f"{len(found)} numbers in {item.stem!r}, not 4")
    S, t1, M, L = found
    per = (M - S) / t1
    if per == 0:
        raise AssertionError("the two readings show no change")
    total = (L - S) / per
    if total <= t1:
        raise AssertionError("the target is reached before the first reading")
    want = total - t1 if "how many more" in item.stem else total
    return verdict(item, [num(c) == want for c in item.choices], f"{want}")


MODEL_HARD = [
    ("cost", R(rf"^An office prints an average of (?P<P>{N}) pages each week\. Its "
               rf"printer uses one ink cartridge for every (?P<E>{N}) pages printed, "
               rf"and each cartridge costs \$(?P<C>{N})\. The office manager wants to "
               rf"lower the weekly cost of ink by \$(?P<cut>{N})\. .+?fewer pages, "
               rf"(?P<v>\w), the office")),
    ("cost", R(rf"^A tour boat travels an average of (?P<P>{N}) miles each week, and it "
               rf"travels an average of (?P<E>{N}) miles on each gallon of fuel\. Fuel "
               rf"for the boat costs \$(?P<C>{N}) per gallon\. The owner of the boat "
               rf"wants to spend \$(?P<cut>{N}) less on fuel each week\. .+?fewer "
               rf"miles, (?P<v>\w), the boat")),
    ("cost", R(rf"^A landscaping company mows an average of (?P<P>{N}) acres of grass "
               rf"each week\. Its mowers use 1 gallon of gasoline for every (?P<E>{N}) "
               rf"acres mowed, and gasoline costs \$(?P<C>{N}) per gallon\. To cut its "
               rf"weekly spending on gasoline by \$(?P<cut>{N}), .+?fewer acres, "
               rf"(?P<v>\w), the company")),
    ("net", R(rf"^An artist sells framed prints through a website\. Each print sells for "
              rf"\$(?P<price>{N}), and the website keeps (?P<fee>{N})% of the sales price "
              rf"of every print sold\. The materials for each print cost the artist "
              rf"\$(?P<make>{N})\. .+?the number of prints, (?P<v>\w), the artist must "
              rf"sell to make a profit of \$(?P<T>{N})\?$")),
    ("net", R(rf"^A beekeeper sells jars of honey at a farmers market for "
              rf"\$(?P<price>{N}) each\. The market charges sellers (?P<fee>{N})% of the "
              rf"price of each jar sold, and filling and labeling each jar costs the "
              rf"beekeeper \$(?P<make>{N})\. .+?the number of jars, (?P<v>\w), the "
              rf"beekeeper must sell to earn a profit of \$(?P<T>{N})\?$")),
    ("net", R(rf"^A band sells T-shirts at its concerts for \$(?P<price>{N}) each\. The "
              rf"concert hall takes (?P<fee>{N})% of the price of each shirt sold, and "
              rf"printing each shirt costs the band \$(?P<make>{N})\. .+?the number of "
              rf"shirts, (?P<v>\w), the band must sell to make a profit of "
              rf"\$(?P<T>{N})\?$")),
]


def check_model_hard(item) -> str:
    """The words fix one value of the unknown; exactly one option must solve to it."""
    for what, pat in MODEL_HARD:
        m = pat.match(item.stem)
        if m is None:
            continue
        g = {k: num(v) for k, v in m.groupdict().items() if k != "v"}
        var = m.group("v")
        if what == "cost":
            # each thing costs C/E dollars, and the savings are `cut` dollars
            target = g["cut"] / (g["C"] / g["E"])
        else:
            each = g["price"] * (1 - g["fee"] / 100) - g["make"]
            if each <= 0:
                raise AssertionError("every unit loses money")
            target = g["T"] / each
        hits = [eq_unknowns(c) == {var} and solution(c) == ("one", target)
                for c in item.choices]
        return verdict(item, hits, f"{var} = {target}")
    raise Unreadable(f"no reader for {item.stem!r}")


TWO_HARD = [
    R(rf"^A science quiz has (?P<n>{N}) questions, and each question is worth either "
      rf"(?P<p>{N}) points or (?P<q>{N}) points\. If (?P<v>\w) of the questions are worth "
      rf"(?P<p2>{N}) points each,"),
    R(rf"^A school is sending (?P<n>{N}) vehicles on a field trip\. Each vehicle is "
      rf"either a bus that seats (?P<p>{N}) passengers or a van that seats (?P<q>{N}) "
      rf"passengers\. If (?P<v>\w) of the vehicles are buses,"),
    R(rf"^A community garden has (?P<n>{N}) rows, and each row is planted with either "
      rf"tomatoes or peppers\. A row of tomatoes needs (?P<p>{N}) liters of water each "
      rf"day, and a row of peppers needs (?P<q>{N}) liters of water each day\. If "
      rf"(?P<v>\w) is the number of rows of tomatoes,"),
    R(rf"^A banquet hall will set up (?P<n>{N}) tables for a dinner\. Each table is "
      rf"either a round table that seats (?P<p>{N}) guests or a long table that seats "
      rf"(?P<q>{N}) guests\. .+? if (?P<v>\w) of the tables are round\?$"),
    R(rf"^A theater sold (?P<n>{N}) tickets for a play\. Each ticket was either a "
      rf"balcony ticket that cost \$(?P<p>{N}) or a main-floor ticket that cost "
      rf"\$(?P<q>{N})\. If (?P<v>\w) of the tickets sold were balcony tickets,"),
    R(rf"^A library packed (?P<n>{N}) boxes of donated books\. Each box held either "
      rf"(?P<p>{N}) hardcover books or (?P<q>{N}) paperback books, but not both\. If "
      rf"(?P<v>\w) of the boxes held hardcover books,"),
]


def check_two_kinds(item) -> str:
    """v of n at p each and the rest at q each is the polynomial (p - q)v + qn;
    an option is right only when it reads back as that polynomial."""
    for pat in TWO_HARD:
        m = pat.match(item.stem)
        if m is None:
            continue
        n, p_, q = (num(m.group(k)) for k in ("n", "p", "q"))
        if "p2" in m.groupdict() and num(m.group("p2")) != p_:
            raise AssertionError("the stem gives the first kind two amounts")
        v = m.group("v")
        want = p_trim([q * n, p_ - q])
        hits = []
        for c in item.choices:
            try:
                got = poly(c)
            except NotPolynomial:
                hits.append(False)
                continue
            hits.append(unknowns(c) <= {v} and p_trim(list(got)) == want)
        return verdict(item, hits, f"the expression {p_ - q}{v} + {q * n}")
    raise Unreadable(f"no reader for {item.stem!r}")


CHECKS = {
    "lin1.chunk_alt1": check_asked_value,
    "lin1.reciprocal_alt1": check_asked_value,
    "lin1.identity_constant_alt1": check_constant,
    "lin1.then_value_easy1_alt1": check_asked_value,
    "lin1.context_two_items_alt1": check_two_items,
    "lin1.combined_total_alt1": check_combined,
    "lin1.times_more_alt1": check_times_more,
    "lin1.context_solve_easy2_alt1": check_context_easy,
    "lin1.identity_constant_easy1_alt1": check_constant,
    "lin1.no_solution_constant_alt1": check_constant,
    "lin1.percent_original_alt1": check_percent,
    "lin1.context_solve_alt1": check_context_solve,
    "lin1.context_solve_hard1": check_rate_readings,
    "lin1.model_context_hard1": check_model_hard,
    "lin1.chunk_hard1": check_asked_value,
    "lin1.expression_in_terms_hard1": check_two_kinds,
    "lin1.count_solutions_hard1": check_count_solutions,
    "lin1.identity_constant_hard1": check_constant,
    "lin1.distribute_decimal": check_asked_value,
    "lin1.times_more": check_times_more,
    "lin1.no_solution_coef": check_no_solution_given,
    "lin1.grouped_sum": check_asked_value,
    "lin1.context_decrease": check_decrease,
    "lin1.same_solution": check_same_solution,
    "lin1.model_fixed_rate": check_fixed_rate,
    "lin1.combined_total": check_combined,
    "lin1.chunk_expression": check_asked_value,
    "lin1.context_two_items": check_two_items,
    "lin1.interpret_coefficient_alt1": check_interpret_rate,
    "lin1.interpret_coefficient_alt2": check_interpret_revenue,
    "lin1.context_solve_easy1": check_context_easy,
    "lin1.context_solve_easy2": check_context_easy,
    "lin1.then_value_easy1": check_asked_value,
    "lin1.count_solutions_easy1": check_count_solutions,
    "lin1.identity_constant_easy1": check_constant,
    "lin1.model_context_easy1": check_model_easy,
    "lin1.distribute_easy1": check_asked_value,
    "lin1.solve": check_asked_value,
    "lin1.distribute": check_asked_value,
    "lin1.then_value": check_asked_value,
    "lin1.chunk": check_asked_value,
    "lin1.reciprocal": check_asked_value,
    "lin1.count_solutions": check_count_solutions,
    "lin1.count_solutions_alt1": check_count_solutions,
    "lin1.identity_constant": check_constant,
    "lin1.no_solution_constant": check_constant,
    "lin1.identity_pair": check_pair,
    "lin1.no_solution_conditions": check_conditions,
    "lin1.zero_chunk": check_zero_chunk,
    "lin1.equivalent_equation": check_equivalent,
    "lin1.context_solve": check_context_solve,
    "lin1.model_count_mix": check_model,
    "lin1.model_context": check_model,
    "lin1.expression_in_terms": check_expression,
    "lin1.interpret_coefficient": check_interpret,
    "lin1.percent_original": check_percent,
}


# ---- meeting 2026-12-07 task 3, group T4: scenario siblings (families/scenario.py)
#
# A scenario stem is assembled from a case's sentences, so these readers never look for a situation's own words.
# They find the two amounts the setup prints and which one is the rate (the one whose sentence says per, each or
# every one of the unit x counts), whether the amount grows or is used up (the words of the setup and of the
# quantity asked about), and the total the question states; then they solve what the page says.

_SN = r"(\d{1,3}(?:,\d{3})+(?:\.\d+)?|\d+(?:\.\d+)?)"      # a number, never swallowing the comma after it


def _alike(a, b):
    """'hour' and 'hours', 'kilogram' and 'kilograms': a shared start of four letters, or a whole short word."""
    if min(len(a), len(b)) >= 4:
        return a[:4] == b[:4]
    return a == b or (b.startswith(a) if len(a) < len(b) else a.startswith(b))


def _counted(xdef):
    """The noun x counts or measures in: 'the number of hours the car is parked' -> 'hours'."""
    m = re.search(r"\bnumber of ([a-z\-]+)", xdef) or re.search(r"\bin ([a-z\-]+)", xdef)
    if not m:
        raise Unreadable(f"no counted noun in {xdef!r}")
    return m.group(1)


def _quantities(setup):
    """Each printed amount in the setup, as (value, unit words, clause). A number joined to a word by a hyphen
    or an age ('at age 3') is not an amount."""
    out = []
    for cl in re.split(r"(?<=\.)\s+|\s+(?:plus|and)\s+", setup):
        for m in re.finditer(r"(\$?)" + _SN + r"(%?)(-?)((?:\s+[a-z\-]+){0,3})", cl):
            if m.group(4) or re.search(r"\bages?\s+$", cl[:m.start()]):
                continue
            unit = {"$"} if m.group(1) else {"%"} if m.group(3) else set(m.group(5).split())
            if unit:
                out.append((num(m.group(2)), unit, cl))
    return out


def _rate_and_start(setup, noun):
    qs = _quantities(setup)

    def marked(cl, strict):
        for words in re.findall(r"\b(?:per|each|every)((?:\s+[a-z\-]+){1,3})", cl, re.I):
            if not strict or any(_alike(w, noun) for w in words.lower().split()):
                return True
        return False
    rate = None
    for strict in (True, False):
        hits = [q_ for q_ in qs if marked(q_[2], strict)]
        if len(hits) == 1:
            rate = hits[0]
            break
        if len(hits) > 1:
            raise Unreadable(f"{len(hits)} amounts read as an amount per unit")
    if rate is None:
        raise Unreadable("no amount reads as an amount per unit")
    rest = [q_ for q_ in qs if q_ is not rate]
    same = [q_ for q_ in rest if any(_alike(u, w) for u in q_[1] for w in rate[1])]
    rest = same if len(same) == 1 else rest
    if len(rest) != 1:
        raise Unreadable(f"{len(rest)} other amounts, not one starting amount")
    return rate[0], rest[0][0]


_DOWN = re.compile(r"\b(left|still (?:in|on|to be|owes?)|remain\w*|owes?|drain\w*|drop\w*|fall\w*|fell|cool\w*|"
                   r"melt\w*|evaporat\w*|los\w*|uses? up|used up|spends?|burn\w*|empties|emptied|unload\w*|"
                   r"feeds?|pours?|hands? out|serves?|removes?|pays? down|decreas\w*|lower\w*|shrink\w*)\b", re.I)


def _setup_input(setup, xdef, ydef, total):
    """The input at which the setup's amount equals the stated total."""
    rate, start = _rate_and_start(plain(setup), _counted(xdef))
    slope = -rate if _DOWN.search(setup + " " + ydef) else rate
    if slope == 0:
        raise Unreadable("a zero rate")
    return (total - start) / slope


SOLVE_SCENARIO = R(rf"^(?P<setup>.*) If (?P<ydef>.+?) is (?P<t>{_SN}), what is (?P<xdef>.+?)\?$")


def check_context_scenario(item) -> str:
    """The setup and the stated total, solved; multiple choice or grid-in."""
    m = SOLVE_SCENARIO.match(item.stem)
    if not m:
        raise Unreadable("not the scenario solve stem")
    want = _setup_input(m.group("setup"), m.group("xdef"), m.group("ydef"), num(m.group("t")))
    if item.fmt == "spr":
        got = num(item.answer)
        if got != want:
            raise AssertionError(f"keyed {got}, but the setup reaches the total at {want}")
        return f"scenario: {want}"
    return verdict(item, [num(c) == want for c in item.choices], f"scenario: {want}")


MODEL_SCENARIO = R(rf"^(?P<setup>.*) Which equation can be used to find (?P<v>\w), (?P<xdef>.+?), if "
                   rf"(?P<ydef>.+?) is (?P<t>{_SN})\?$")


def check_model_scenario(item) -> str:
    """Each equation solved; exactly one gives the input the setup and the stated total force."""
    m = MODEL_SCENARIO.match(item.stem)
    if not m:
        raise Unreadable("not the scenario model stem")
    var = m.group("v")
    want = _setup_input(m.group("setup"), m.group("xdef"), m.group("ydef"), num(m.group("t")))
    hits = []
    for c in item.choices:
        if eq_unknowns(c) != {var}:
            hits.append(False)
            continue
        hits.append(solution(c) == ("one", want))
    return verdict(item, hits, f"{var} = {want}")


CHECKS.update({
    "lin1.context_solve_alt2": check_context_scenario,
    "lin1.model_context_alt1": check_model_scenario,
})

# grid-in frames: the stem reader above also decides a typed answer
SPR_CHECKS = {
    "lin1.context_solve_alt2": check_context_scenario,
}


# second batch: lin1.interpret_coefficient_alt3, lin1.model_fixed_rate_alt1, lin1.context_decrease_alt1

INTERPRET_SCENARIO = R(rf"^.+?\. The equation (?P<m>{_SN})(?P<v>[a-z]) \+ (?P<b>{_SN}) = (?P<t>{_SN}) can be used "
                       rf"to find (?P=v), .+?, when (?P<ydef>.+?),? is (?P<t2>{_SN})\. Which of the following is the "
                       rf"best interpretation of the number (?P<n>{_SN}) in this context\?$")


def check_interpret_scenario(item) -> str:
    """m*u + b = total. Each sentence claims the asked number is one quantity of the amount b + m*u, worked out
    from the printed equation: the increase for one more unit, the units to double from b, the amount at 1, the
    units to grow by a printed number. Exactly one claim may equal the asked number."""
    m = INTERPRET_SCENARIO.match(plain(item.stem))
    if not m:
        raise Unreadable("not the scenario interpretation stem")
    rate, start, total, want = (num(m.group(k)) for k in ("m", "b", "t", "n"))
    if num(m.group("t2")) != total:
        raise AssertionError("the equation's total is not the total the sentence states")
    if rate != want:
        raise AssertionError(f"the stem asks about {want}, but the coefficient is {rate}")
    if (total - start) / rate <= 0:
        raise AssertionError("the equation does not reach its total at a positive input")
    ydef = m.group("ydef").lower()
    hits = []
    for c in item.choices:
        t = plain(c).strip()
        if ydef not in t.lower():
            raise Unreadable(f"{c!r} is not about {ydef!r}")
        if re.match(r"^The increase in .+ for each additional [a-z\- ]+$", t):
            said = rate
        elif re.match(r"^The number of [a-z\- ]+ it takes for .+ to double$", t):
            said = start / rate
        elif (g := re.match(rf"^The number of [a-z\- ]+ it would take for .+ to increase by (?P<k>{_SN})$", t)):
            said = num(g.group("k")) / rate
        elif re.search(r" when .+ is 1$", t):
            said = start + rate
        else:
            raise Unreadable(f"{c!r} is not a claim this reader knows")
        hits.append(said == want)
    return verdict(item, hits, f"the number {want} is the rate")


FIXED_SCENARIO = [
    R(rf"^(?P<setup>.*?\.) (?P<ydef>[A-Z][^.]*?) is (?P<t>{_SN})\. Which equation represents this situation, "
      rf"where (?P<v>\w) is (?P<xdef>.+?)\?$"),
    R(rf"^(?P<setup>.*) If (?P<ydef>.+?) is (?P<t>{_SN}), which of the following equations can be used to find "
      rf"(?P<v>\w), (?P<xdef>.+?)\?$"),
]


def check_fixed_rate_scenario(item) -> str:
    """Each equation solved; exactly one gives the input the setup and the stated total force."""
    for pat in FIXED_SCENARIO:
        m = pat.match(item.stem)
        if m:
            break
    else:
        raise Unreadable("not a scenario fixed-rate stem")
    var = m.group("v")
    want = _setup_input(m.group("setup"), m.group("xdef"), m.group("ydef"), num(m.group("t")))
    hits = [eq_unknowns(c) == {var} and solution(c) == ("one", want) for c in item.choices]
    return verdict(item, hits, f"{var} = {want}")


DECREASE_SCENARIO = R(rf"^(?P<setup>.*) What is (?P<xdef>.+?) when (?P<ydef>.+?) is (?P<t>{_SN})\?$")


def check_decrease_scenario(item) -> str:
    """The setup and the amount left, solved; multiple choice or grid-in. The setup must read as used up."""
    m = DECREASE_SCENARIO.match(item.stem)
    if not m:
        raise Unreadable("not the scenario decrease stem")
    if not _DOWN.search(m.group("setup") + " " + m.group("ydef")):
        raise AssertionError("the setup does not read as an amount used up")
    want = _setup_input(m.group("setup"), m.group("xdef"), m.group("ydef"), num(m.group("t")))
    if item.fmt == "spr":
        got = num(item.answer)
        if got != want:
            raise AssertionError(f"keyed {got}, but the amount reaches what is left at {want}")
        return f"decrease: {want}"
    return verdict(item, [num(c) == want for c in item.choices], f"decrease: {want}")


CHECKS.update({
    "lin1.interpret_coefficient_alt3": check_interpret_scenario,
    "lin1.model_fixed_rate_alt1": check_fixed_rate_scenario,
    "lin1.context_decrease_alt1": check_decrease_scenario,
})
SPR_CHECKS["lin1.context_decrease_alt1"] = check_decrease_scenario

# task 3 wave 2 (families/scenario_w2.py): lin1.expression_in_terms_alt1, read from the printed page
W2_RATE = R(r"^(?P<setup>.+?) If (?P<v>\w) is (?P<xdef>.+?), which of the following expressions represents "
            r"(?P<ydef>.+?)\?$")
W2_KINDS = R(rf"^.+? On one day, a total of (?P<n>{N}) (?P<ma>.+?) and (?P<mb>.+?) were sold\. "
             rf"Each (?P<a>.+?) sold for \$(?P<pa>{N}), and each (?P<b>.+?) sold for \$(?P<pb>{N})\. "
             rf"If (?P<v>\w) is (?P<xdef>.+?) that day, which of the following expressions represents the total "
             rf"amount, in dollars, of that day's sales of (?P=ma) and (?P=mb)\?$")


def _stems4(text: str) -> set:
    return {w[:4] for w in re.findall(r"[a-z]+", text.lower()) if len(w) >= 4}


def check_expression_alt1(item) -> str:
    m = W2_KINDS.match(item.stem)
    if m:
        n, pa, pb, v = num(m.group("n")), num(m.group("pa")), num(m.group("pb")), m.group("v")
        # which plural the definition names: "the number of quilts sold" holds "quilts", not "placemats"
        xa, xb = (f" {m.group('ma')} " in f" {m.group('xdef')} "), (f" {m.group('mb')} " in f" {m.group('xdef')} ")
        if xa == xb:
            xa, xb = len(_stems4(m.group("xdef")) & _stems4(m.group("a"))), \
                len(_stems4(m.group("xdef")) & _stems4(m.group("b")))
        if xa == xb:
            raise Unreadable(f"{m.group('xdef')!r} names both items or neither")
        mine, other = (pb, pa) if xb > xa else (pa, pb)
        want = (other * n, mine - other)          # x at its own price, the other n - x at theirs
    else:
        m = W2_RATE.match(item.stem)
        if not m:
            raise Unreadable(f"no reader for {item.stem!r}")
        v = m.group("v")
        nums = re.findall(rf"(?<![\w.]){N}", m.group("setup"))
        if len(nums) != 1:
            raise Unreadable(f"the setup prints {len(nums)} numbers, not one rate")
        want = (Q(0), num(nums[0]))
    hits = []
    for c in item.choices:
        try:
            got = poly(c)
        except NotPolynomial:
            hits.append(False)
            continue
        hits.append(unknowns(c) == {v} and p_trim(list(got)) == p_trim(list(want)))
    return verdict(item, hits, f"the expression {want[1]}{v} + {want[0]}")


CHECKS["lin1.expression_in_terms_alt1"] = check_expression_alt1


# ------------------------------------------------- proving the check bites

def _frac(v: Q) -> str:
    return str(v.numerator) if v.denominator == 1 else f"({v.numerator}/{v.denominator})"


def _same_equation(eq: str, k: int) -> str:
    """The printed equation again, scaled by k: the same mathematics, a string
    that shares almost nothing with the original."""
    d = gathered(eq)
    var = eq_unknowns(eq).pop()
    return f"{_frac(d[1] * k)}{var} = {_frac(-d[0] * k)}"


def _draw(name: str, want=lambda it: True):
    for seed in range(600):
        try:
            item = generate(name, seed)
        except ItemError:
            continue
        if item.fmt == "mcq" and want(item):
            item.choices = list(item.choices)
            return item
    raise RuntimeError(f"no {name} draw to injure")


def selftest() -> int:
    """Seven faults, injected on purpose. A check nobody has seen fail is worth
    nothing, so each has to be reported, and by the right half of the assertion.
    Two of the seven are the defects this check actually found, rebuilt by hand
    now that the generators refuse to draw them."""
    cases = []

    # 1. a second equation that models the situation, printed rearranged --
    #    the defect this topic is most exposed to
    item = _draw("lin1.model_context")
    item.choices[(keyed(item) + 1) % 4] = _same_equation(item.choices[keyed(item)], 1)
    cases.append(("the key rearranged", item, CHECKS["lin1.model_context"]))

    # 2. a second equation equivalent to the given one, this time scaled
    item = _draw("lin1.equivalent_equation")
    item.choices[(keyed(item) + 2) % 4] = _same_equation(item.choices[keyed(item)], 2)
    cases.append(("a second equivalent equation", item,
                  CHECKS["lin1.equivalent_equation"]))

    # 3. a second pair that also makes the equation an identity: the keyed pair
    #    with one value written another way
    item = _draw("lin1.identity_pair")
    key = item.choices[keyed(item)]
    item.choices[(keyed(item) + 1) % 4] = re.sub(r"= ([-\u2212]?\d+) and",
                                                 r"= \1.0 and", key)
    cases.append(("the key's pair written twice", item, CHECKS["lin1.identity_pair"]))

    # 4. two options that give the same solution count, spelled differently
    item = _draw("lin1.count_solutions",
                 lambda it: "Exactly one" in it.choices)
    spot = (item.choices.index("Exactly one") + 1) % 4
    item.choices[spot] = "Exactly 1"
    cases.append(("one count spelled two ways", item, CHECKS["lin1.count_solutions"]))

    # 5. the right answer attached to the wrong letter
    item = _draw("lin1.interpret_coefficient")
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("the key moved a letter", item, CHECKS["lin1.interpret_coefficient"]))

    # 6. the found defect, rebuilt: at 4n + 16 = 28 the tree doubles its height
    #    in 16/4 = 4 years, so the distractor describes the number 4 as truly as
    #    the key does
    item = _draw("lin1.interpret_coefficient")
    item.stem = ("4n + 16 = 28 A tree had a height of 16 feet when it was planted. The "
                 "equation above can be used to find how many years n it took the tree "
                 "to reach a height of 28 feet. Which of the following is the best "
                 "interpretation of the number 4 in this context?")
    item.choices = ["The height, in feet, of the tree when the tree was 1 year old",
                    "The average number of years it takes similar trees to grow 28 feet",
                    "The number of years it took the tree to double its height",
                    "The average number of feet that the tree grew per year"]
    item.answer = "D"
    cases.append(("a distractor that is also true of the number", item,
                  CHECKS["lin1.interpret_coefficient"]))

    # 7. the other found defect, rebuilt: 9n + 7n + 4n = 60 and 8n + 36 = 60 are
    #    both true for n = 3
    item = _draw("lin1.model_count_mix")
    item.stem = ("A manufacturing plant makes 9-inch, 7-inch, and 4-inch ceramic tiles. "
                 "During a certain day, the number of 9-inch ceramic tiles that the "
                 "manufacturing plant makes is 7 times the number n of 7-inch ceramic "
                 "tiles it makes, and the number of 4-inch ceramic tiles it makes is 36. "
                 "During this day, the manufacturing plant makes 60 ceramic tiles total. "
                 "Which equation represents this situation?")
    item.choices = ["7n + 36 = 60", "9n + 7n + 4n = 60", "9(7n) + 7n + 4(36) = 60",
                    "8n + 36 = 60"]
    item.answer = "D"
    cases.append(("two equations true for the same n", item,
                  CHECKS["lin1.model_count_mix"]))

    # 8. math wave m1: a rate distractor that is also true of the number. At
    #    3t + 9 = 21 the snow doubles its depth in 9/3 = 3 hours.
    item = _draw("lin1.interpret_coefficient_alt1",
                 lambda it: it.params["scene"] == "snow")
    item.stem = ("When a snowstorm began, the snow on the ground at a weather station "
                 "was 9 inches deep. Snow then fell at a constant rate until the snow was "
                 "21 inches deep. The number of hours, t, that this took can be found "
                 "with the equation 3t + 9 = 21. What does the number 3 represent in "
                 "this equation?")
    item.choices = ["The depth of the snow, in inches, after 1 hour of the storm",
                    "The number of inches of snow that fell each hour",
                    "The number of hours it would take for 21 inches of snow to fall on "
                    "bare ground",
                    "The number of hours it took for the depth of the snow to double"]
    item.answer = "B"
    cases.append(("a rate distractor also true of the number", item,
                  CHECKS["lin1.interpret_coefficient_alt1"]))

    # 9. two revenue-for-all claims, one of them the key
    item = _draw("lin1.interpret_coefficient_alt2")
    k = keyed(item)
    item.choices[(k + 1) % 4] = item.choices[k].replace("The ", "The total ", 1)
    cases.append(("a second revenue-for-all claim", item,
                  CHECKS["lin1.interpret_coefficient_alt2"]))

    # 10. an easy context with its key moved to the wrong letter
    item = _draw("lin1.context_solve_easy1")
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("an easy key on the wrong letter", item,
                  CHECKS["lin1.context_solve_easy1"]))

    # 11. an easy model with a second equation that has the key's solution
    item = _draw("lin1.model_context_easy1")
    item.choices[(keyed(item) + 1) % 4] = _same_equation(item.choices[keyed(item)], 3)
    cases.append(("an easy model rearranged", item, CHECKS["lin1.model_context_easy1"]))

    # 12. C2: a second option with the same solution as the given equation
    item = _draw("lin1.same_solution")
    item.choices[(keyed(item) + 1) % 4] = _same_equation(item.choices[keyed(item)], 2)
    cases.append(("a second same-solution equation", item,
                  CHECKS["lin1.same_solution"]))

    # 13. C2: the fixed-and-rate model printed rearranged
    item = _draw("lin1.model_fixed_rate", lambda it: "." not in it.choices[keyed(it)])
    item.choices[(keyed(item) + 2) % 4] = _same_equation(item.choices[keyed(item)], 1)
    cases.append(("a fixed-rate model rearranged", item,
                  CHECKS["lin1.model_fixed_rate"]))

    # 14. C2: a time on the wrong letter
    item = _draw("lin1.context_decrease")
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("a decrease key on the wrong letter", item,
                  CHECKS["lin1.context_decrease"]))

    # 15. m2: a second equation for the two-step model, printed rearranged
    item = _draw("lin1.model_context_hard1")
    item.choices[(keyed(item) + 1) % 4] = _same_equation(item.choices[keyed(item)], 2)
    cases.append(("a two-step model rearranged", item, CHECKS["lin1.model_context_hard1"]))

    # 16. m2: the two-kinds total written a second way among the options
    item = _draw("lin1.expression_in_terms_hard1")
    k = keyed(item)
    v = item.params["var"]
    n, p_, q = (int(item.params[x]) for x in ("n", "p", "q"))
    item.choices[(k + 1) % 4] = f"{p_}{v} + {q}({n} - {v})"
    cases.append(("the two-kinds total unexpanded", item,
                  CHECKS["lin1.expression_in_terms_hard1"]))

    # 17. m2: a rate-from-two-readings time on the wrong letter
    item = _draw("lin1.context_solve_hard1")
    item.answer = "ABCD"[(keyed(item) + 1) % 4]
    cases.append(("a two-readings key on the wrong letter", item,
                  CHECKS["lin1.context_solve_hard1"]))

    # 18. task 3: a scenario model with a second equation that has the key's solution, and a scenario grid-in
    #     keyed with the total divided by the rate (the start left in)
    item = _draw("lin1.model_context_alt1")
    item.choices[(keyed(item) + 1) % 4] = _same_equation(item.choices[keyed(item)], 2)
    cases.append(("a scenario model rearranged", item, CHECKS["lin1.model_context_alt1"]))
    item = next(it for it in (generate("lin1.context_solve_alt2", s) for s in range(400)) if it.fmt == "spr")
    item.answer = str(Q(item.params["total"]).limit_denominator() / abs(Q(item.params["m"]).limit_denominator()))
    cases.append(("a scenario grid-in keyed without taking off the start", item,
                  SPR_CHECKS["lin1.context_solve_alt2"]))

    # 19. task 3, second batch: an interpretation whose start is the square of the rate (so "the units to double"
    #     is also true of the number), a fixed-rate model with a second equation that has the key's solution, and
    #     a decrease grid-in keyed with the start divided by the rate (the amount left not taken off)
    item = _draw("lin1.interpret_coefficient_alt3",
                 lambda it: Q(it.params["coef"]).limit_denominator().denominator == 1
                 and it.params["coef"] ** 2 < it.params["total"])
    mm = int(item.params["coef"])
    item.stem = re.sub(rf"(?<=\d{re.escape(item.params['var'])} \+ )[\d,.]+(?= = )", f"{mm * mm:,}", item.stem)
    cases.append(("a scenario interpretation also true of the doubling", item,
                  CHECKS["lin1.interpret_coefficient_alt3"]))
    item = _draw("lin1.model_fixed_rate_alt1", lambda it: "." not in it.choices[keyed(it)])
    item.choices[(keyed(item) + 1) % 4] = _same_equation(item.choices[keyed(item)], 2)
    cases.append(("a scenario fixed-rate model rearranged", item, CHECKS["lin1.model_fixed_rate_alt1"]))
    item = next(it for it in (generate("lin1.context_decrease_alt1", s) for s in range(400)) if it.fmt == "spr")
    item.answer = str(Q(item.params["start"]).limit_denominator() / Q(item.params["rate"]).limit_denominator())
    cases.append(("a scenario decrease grid-in keyed without taking off what is left", item,
                  SPR_CHECKS["lin1.context_decrease_alt1"]))

    # task 3 wave 2: a scenario expression keyed one letter off
    item = _draw("lin1.expression_in_terms_alt1")
    item.answer = "ABCD"[("ABCD".index(item.answer) + 1) % 4]
    cases.append(("a scenario expression keyed one letter off", item, CHECKS["lin1.expression_in_terms_alt1"]))

    # task 3 wave 3: a two-items count keyed one letter off; a two-reductions price with a second option as
    # close to the page's value as the key
    item = _draw("lin1.context_two_items_alt2")
    item.answer = "ABCD"[("ABCD".index(item.answer) + 1) % 4]
    cases.append(("a scenario two-items count keyed one letter off", item, CHECKS["lin1.context_two_items_alt2"]))
    def _w3_want(it):
        return Q(it.params["paid"]).limit_denominator(100) / (
            (1 - Q(it.params["d1"]).limit_denominator(100)) * (1 - Q(it.params["d2"]).limit_denominator(100)))
    item = _draw("lin1.percent_original_alt2", lambda it: _w3_want(it) != num(it.choices[keyed(it)]))
    i = keyed(item)
    # the key restated to the cent: exactly as close to the page's value as the key itself
    item.choices[(i + 1) % 4] = item.choices[i] + ".00"
    cases.append(("a scenario two-reductions price with a second option as close as the key", item,
                  CHECKS["lin1.percent_original_alt2"]))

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
    """The same assertions over the official option sets, as transcribed."""
    import random

    from satbank.topic import load_topics

    bad = checked = gridins = 0
    for src in load_topics()["linear_equations_in_one_variable"].sources:
        item = src.build(random.Random(0))
        if item.fmt != "mcq":
            gridins += 1
            continue
        # a template prints its shape after the name: lin1.solve.over
        name = ".".join(item.template.split(".")[:2])
        if name not in CHECKS:
            print(f" FAIL  {src.id}: nothing reads {item.template} back")
            bad += 1
            continue
        try:
            CHECKS[name](item)
            checked += 1
        except (AssertionError, Unreadable) as exc:
            bad += 1
            print(f" FAIL  {src.id} ({item.template}): {exc}")
            print(item.pretty())
    print(f"\n{checked} official option sets read back, {gridins} grid-ins skipped"
          + ("" if not bad else f", {bad} with a defect"))
    return 1 if bad else 0


# ------------------------------------------------------------------ driver

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--draws", type=int, default=600,
                    help="seeds to try per template (default 600)")
    ap.add_argument("--template", action="append",
                    help="check only this template; repeatable")
    ap.add_argument("--selftest", action="store_true",
                    help="inject seven faults and show each one caught")
    ap.add_argument("--sources", action="store_true",
                    help="check the official option sets instead of draws")
    ap.add_argument("--all", action="store_true",
                    help="report every defect, not just the first of a kind")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    if args.sources:
        return check_sources()

    worst = 0
    for name in args.template or list(CHECKS):
        checker = CHECKS[name]
        made = skipped = bad = 0
        what = ""
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            if item.fmt != "mcq":
                skipped += 1
                continue
            try:
                what = checker(item)
                made += 1
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1 or args.all:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
        mark = "  ok  " if not bad else " FAIL "
        tail = f", {skipped:,} grid-ins" if skipped else ""
        print(f"{mark} {name:<30} {made:>5,} items, {bad} defects{tail}   ({what})")
        worst |= 1 if bad else 0
    for name, checker in SPR_CHECKS.items():           # task 3: grid-in frames read from the stem
        if args.template and name not in args.template:
            continue
        made = bad = 0
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            if item.fmt != "spr":
                continue
            made += 1
            try:
                checker(item)
            except (AssertionError, Unreadable) as exc:
                bad += 1
                if bad == 1 or args.all:
                    print(f"\n{name} seed {seed}: {exc}")
                    print(item.pretty())
        print(f"{'  ok  ' if not bad else ' FAIL '} {name + ' [grid-in]':<30} {made:>5,} items, {bad} defects")
        worst |= 1 if bad else 0
    return worst


# task 3 wave 3, group W3c (families/scenario_w3.py): read from the printed page only

import difflib  # noqa: E402  (this section's own import, kept beside the code it serves)

W3_TWO = R(rf"Each (?P<a>.+?) (?:sells for|costs) \$(?P<pa>{N}), and each (?P<b>.+?) (?:sells for|costs) "
           rf"\$(?P<pb>{N})\. If (?P<n1>{N}) (?P<m1>.+?) and some (?P<m2>.+?) are (?P<v>sold|bought|ordered) for a "
           rf"total of \$(?P<t>{N}), how many (?P=m2) are (?P=v)\?$")


def check_two_items_w3(item) -> str:
    """The given count is of whichever item its plural names (the closer of the two printed singulars); the asked
    count is what the money left buys at the other price."""
    m = W3_TWO.search(item.stem)
    if m is None:
        raise Unreadable(f"no reader for {item.stem!r}")
    pa, pb, n1, t = num(m.group("pa")), num(m.group("pb")), num(m.group("n1")), num(m.group("t"))

    def near(x, y):
        return difflib.SequenceMatcher(None, x, y).ratio()
    to_a = near(m.group("m1"), m.group("a")) - near(m.group("m1"), m.group("b"))
    back = near(m.group("m2"), m.group("b")) - near(m.group("m2"), m.group("a"))
    if to_a == 0 or back == 0 or (to_a > 0) != (back > 0):
        raise Unreadable("the two plurals do not tell the two items apart")
    p1, p2 = (pa, pb) if to_a > 0 else (pb, pa)
    want = (t - p1 * n1) / p2
    if want <= 0 or want.denominator != 1:
        raise AssertionError(f"the page gives {want} of an item")
    if item.fmt == "spr":
        if num(item.answer) != want:
            raise AssertionError(f"keyed {item.answer}, but the page gives {want}")
        return f"{want}"
    return verdict(item, [num(c) == want for c in item.choices], f"{want}")


W3_PCT = R(rf"is first reduced by (?P<d1>{N})%\. A customer then receives an additional (?P<d2>{N})% off the reduced "
           rf"price and pays \$(?P<paid>{N})\. Which of the following best approximates .+, in dollars\?$")


def check_percent_w3(item) -> str:
    """'Best approximates' is decided by distance from what the page gives, so two equally close options fail."""
    m = W3_PCT.search(item.stem)
    if m is None:
        raise Unreadable(f"no reader for {item.stem!r}")
    left = (1 - num(m.group("d1")) / 100) * (1 - num(m.group("d2")) / 100)
    if left <= 0:
        raise AssertionError("the two reductions leave nothing to pay")
    want = num(m.group("paid")) / left
    gaps = [abs(num(c) - want) for c in item.choices]
    return verdict(item, [g == min(gaps) for g in gaps], f"about {float(want):,.2f}")


CHECKS.update({
    "lin1.context_two_items_alt2": check_two_items_w3,
    "lin1.percent_original_alt2": check_percent_w3,
})
SPR_CHECKS["lin1.context_two_items_alt2"] = check_two_items_w3


# task 5: siblings that never print an unnamed filler (families/fillers.py)
CHECKS.update({
    "lin1.distribute_alt1": check_asked_value,
    "lin1.then_value_alt1": check_asked_value,
})


if __name__ == "__main__":
    sys.exit(main())
