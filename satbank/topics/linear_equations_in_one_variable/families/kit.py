"""How a linear equation is printed, and how its options are assembled.

Every template in this topic writes an equation, so the rendering lives here
once: a term, a linear side, a bracketed product, and the eight sentence
shapes the source items use to wrap an equation. Nothing here computes an
answer -- the algebra stays in the templates, and is re-derived in `audit.py`
from the parameters alone.
"""

from __future__ import annotations

import random
import re
from fractions import Fraction as Q

from ....exact import E, Exact
from ....expr import fmt_frac, fmt_num
from ....item import ItemError, Mis, assemble, gridin_mistakes, hands_the_key_over

__all__ = ["Q", "E", "num", "dec", "term", "side", "paren", "eq_of", "frame_stem",
           "choices", "spr_mistakes", "pick", "sent", "money", "over", "sign_join",
           "VARS", "FRAMES", "griddable", "plainly", "article"]

VARS = ["x", "n", "p", "t", "w", "y", "m", "z", "q", "j"]

MINUS = "\N{MINUS SIGN}"        # U+2212, the sign a typeset page prints


def typeset(s: str) -> str:
    """The minus as the page prints it, not as a keyboard types it.

    `Exact.plain()` typesets its sign, and neither the shared `fmt_frac` nor
    Python's own integer formatting does, so a stem rendered here used to read
    `-n - 12 = 11` above options that read `-23`. Both spellings on one page
    is the defect; which one wins is the SAT's business, and the SAT prints
    U+2212. Every reader in the engine folds the two together -- `norm_text`,
    `numeral`, and this topic's own `option_check.plain` -- so this changes
    what is printed and not what compares equal.

    Applied inside the number and expression renderers only. A stem is prose as
    well as algebra, and `a 30-sided polygon` keeps its hyphen.
    """
    return s.replace("-", MINUS)


def sign_join(parts: list[str]) -> str:
    """Join already-signed terms into a readable sum: '3x - 7', not '3x + -7'.

    The engine's shared `expr.sign_join` decides that a part is negative with
    `startswith("-")`, which is the ASCII hyphen only. Once these renderers
    typeset the sign it would read every term as positive and print `3x + -7`,
    so the topic needs a join that knows both spellings. Nothing else differs.
    """
    out = parts[0]
    for p in parts[1:]:
        out += f" {MINUS} {p[1:]}" if p.startswith(("-", MINUS)) else f" + {p}"
    return out


# ----------------------------------------------------------------- numbers

def num(v, decimal: bool = False) -> str:
    """A number as an SAT option prints it: 8, −11, 1,100, 1/2, 0.001."""
    v = Q(v)
    if decimal:
        return dec(v)
    if v.denominator == 1:
        n = v.numerator
        return typeset(f"{n:,}" if abs(n) >= 1000 else str(n))
    return typeset(fmt_frac(v))


def dec(v) -> str:
    s = f"{float(Q(v)):.10f}".rstrip("0").rstrip(".")
    return typeset(s) if s else "0"


GRID_DENOMS = (1, 2, 4, 5, 10, 20, 25, 50, 100)


def griddable(v, loose: bool = False) -> bool:
    """What a student can actually enter. The source's grid-ins are whole
    numbers or one or two decimal places, except where the answer is a
    fraction the item itself forces."""
    d = Q(v).denominator
    return d <= 1000 if loose else d in GRID_DENOMS


def plainly(v) -> str:
    """A number inside a rationale: 8, 22.4, and 6/7 when it has no decimal."""
    v = Q(v)
    if v.denominator == 1:
        return num(v)
    d = v.denominator
    while d % 2 == 0:
        d //= 2
    while d % 5 == 0:
        d //= 5
    return dec(v) if d == 1 and v.denominator <= 10_000 else num(v)


def article(n) -> str:
    """'a 30-sided polygon', but 'an 80-sided polygon'."""
    head = str(abs(int(n)))
    return "an" if head[0] == "8" or head[:2] in ("11", "18") else "a"


def money(v, cents: bool = True) -> str:
    v = Q(v)
    if cents:
        return f"${float(v):,.2f}"
    return f"${int(v):,}"


# ------------------------------------------------------------- expressions

def term(c, var: str, decimal: bool = False) -> str:
    """The x-term: 'x', '−x', '3x', '−(1/6)x', '0.8t'."""
    c = Q(c)
    if c == 1:
        return var
    if c == -1:
        return f"{MINUS}{var}"
    if c.denominator != 1 and not decimal:
        sign = MINUS if c < 0 else ""
        return f"{sign}({fmt_frac(abs(c))}){var}"
    return f"{num(c, decimal)}{var}"


def side(m, b, var: str, const_first: bool = False, decimal: bool = False) -> str:
    """One side of an equation: '5p + 180', '112 − x', '2 + x', '60'."""
    m, b = Q(m), Q(b)
    if m == 0:
        return num(b, decimal)
    if b == 0:
        return term(m, var, decimal)
    parts = [num(b, decimal), term(m, var, decimal)] if const_first else \
            [term(m, var, decimal), num(b, decimal)]
    return sign_join(parts)


def paren(c, inner: str, decimal: bool = False) -> str:
    """A coefficient against a bracket: '2(w + 5)', '−(x − 3)', '(1/4)(x + 5)'."""
    c = Q(c)
    if c == 1:
        return f"({inner})"
    if c == -1:
        return f"{MINUS}({inner})"
    if c.denominator != 1 and not decimal:
        sign = MINUS if c < 0 else ""
        return f"{sign}({fmt_frac(abs(c))})({inner})"
    return f"{num(c, decimal)}({inner})"


def over(a, den, var: str) -> str:
    """The variable written over a denominator: '4x/5', 'x/8', '2n/5'."""
    return f"{term(a, var)}/{num(den)}"


def eq_of(lhs: str, rhs: str) -> str:
    return f"{lhs} = {rhs}"


def sent(text: str) -> str:
    """One space between words, and nothing hanging off the end."""
    return re.sub(r"\s+", " ", text).strip()


# -------------------------------------------------------------- the frames

# How the source wraps an equation in a question. Each takes the equation and
# the variable and returns the whole stem.
FRAMES = {
    "displayed": lambda eq, v: f"{eq} What value of {v} is the solution to the given equation?",
    "above": lambda eq, v: f"{eq} In the equation above, what is the value of {v} ?",
    "of_above": lambda eq, v: f"{eq} What value of {v} is the solution of the equation above?",
    "satisfies": lambda eq, v: f"What value of {v} satisfies the equation {eq}?",
    "solution_to": lambda eq, v: f"What is the solution to the equation {eq}?",
    "value_solution": lambda eq, v: f"What value of {v} is the solution to the equation {eq}?",
    "for_what": lambda eq, v: f"For what value of {v} does {eq} ?",
    "if_value": lambda eq, v: f"If {eq}, what is the value of {v} ?",
}
FRAME_NAMES = list(FRAMES)


def frame_stem(frame: str, eq: str, var: str) -> str:
    return sent(FRAMES[frame](eq, var))


# ------------------------------------------------------------ option sets

_LETTERS = re.compile(r"[a-zA-Z]")


def _surface(opt: str) -> tuple:
    """What an option looks like at a glance -- the signature the quality gate
    uses. The sign is part of it: a lone negative key is guessable.

    Both minus signs count. Options are printed by `Exact.plain()`, which
    typesets the sign as U+2212, while a decimal option formatted here still
    carries the ASCII hyphen. Reading only the hyphen made this guard blind to
    every negative it exists to catch: a negative key read as positive matched
    the three positives around it and the draw was waved through.
    """
    return (bool(_LETTERS.search(opt.replace("pi", "").replace("π", ""))),
            "π" in opt or "pi" in opt, "√" in opt or "sqrt" in opt,
            "/" in opt, "." in opt, opt.strip().startswith(("-", "\N{MINUS SIGN}")))


def _surface_first(key: Exact, mistakes: list[Mis], fmt_value=None) -> list[Mis]:
    """Reorder so a distractor printed like the key is offered first.

    `assemble` refuses to leave the key alone as the only fraction and insists
    one distractor share its sign, but sign and form are checked separately:
    a key of −210 sitting among −1/15, 56 and 84 satisfies both and is still
    the only plain negative on the page. The rule is about the whole printed
    surface, so rank on the whole printed surface -- same look first, then
    merely the same sign, then the rest.

    This only reorders the pool; it never invents an option. If the template
    has named no misconception that lands on the key's surface, `choices`
    still refuses the draw.
    """
    show = (lambda v: fmt_value(v)) if fmt_value else (lambda v: v.plain())
    want = _surface(show(key))
    neg = float(key) < 0

    def rank(m: Mis) -> int:
        if m.value is None:
            return 3
        if _surface(show(m.value)) == want:
            return 0
        return 1 if (float(m.value) < 0) == neg else 2

    return sorted(mistakes, key=rank)


def pick(pool: dict, wrongs: list | None) -> list[Mis]:
    """The misconceptions this draw offers, in the order they are offered.

    A source item names the three College Board actually printed; a free draw
    gets the whole pool and lets `assemble` choose. Without this a fractional
    wrong answer the source prints loses its place to an integer one, because
    `assemble` prefers a distractor shaped like the key.
    """
    keys = list(pool) if wrongs is None else list(wrongs)
    out = []
    for k in keys:
        if k not in pool:
            raise ItemError(f"no misconception named {k!r}")
        if pool[k].value is not None:
            out.append(pool[k])
    return out


def _exact(m: Mis) -> Mis:
    """Templates work in Fractions; `assemble` compares Exacts."""
    if m.value is None or isinstance(m.value, Exact):
        return m
    return Mis(m.reason, E(Q(m.value)))


def choices(key: Exact, mistakes: list[Mis], rng: random.Random, fmt_value=None):
    """assemble(), and then the rule the gate enforces about surface form.

    Equation answers are signed, so `signed=True`; they solve rather than
    measure, so the fallback near-misses shift rather than scale.

    Which three of the pool print is `assemble`'s `shortlist` now, and whether
    the printed four give the answer away is `item.hands_the_key_over` -- the
    same test `check` applies, rather than a local near-miss of it. The guard
    here used to demand that another option share the key's shape exactly,
    which is stricter than the rule: four options that all look different give
    nothing away, because then nothing is lone. That strictness was discarding
    draws the gate would have passed -- 715 of every 4,000 in `distribute`
    alone -- and the discarded ones were a systematic slice, not a random one.
    """
    mistakes = [_exact(m) for m in mistakes if m.value is not None]
    built = assemble(key, mistakes, rng, fmt_value=fmt_value,
                     signed=True, fillers="shift", shortlist=True)
    if len(set(built[0])) != 4:
        raise ItemError("two values rendered the same way")
    if hands_the_key_over(built[0], built[3]):
        raise ItemError("the printed options would hand the key over")
    return built


def spr_mistakes(key: Exact, mistakes: list[Mis]) -> list[Mis]:
    """The options' own misconceptions, as a grid-in's named wrong answers."""
    return gridin_mistakes(key, [_exact(m) for m in mistakes])


# ------------------------------------------------- how many solutions: names

def count_reasons(truth: str, var: str, two: str = "Exactly two",
                  terms: int | None = None, one_sided: bool = False) -> dict[str, str]:
    """The mistake behind each wrong count, for the solution set the equation has.

    Meeting 2026-12-07, task 5: one fixed set of names served every equation,
    so an equation with one solution (8w + 28 = 6w + 10) told a student who
    chose "Zero" that the variable terms had cancelled, which they cannot. The
    names now depend on what the equation really does, and "Exactly two" names
    the expectation that leads there instead of a term count that gives 4.
    """
    if truth == "one" and one_sided:
        out = {"none": f"assumed the {var}-term cancels, though {var} appears on one "
                       f"side only",
               "many": f"assumed every value of {var} works, though {var} appears on one "
                       f"side only"}
    elif truth == "one":
        out = {"none": f"assumed the {var}-terms cancel, though the two sides have "
                       f"different coefficients of {var}",
               "many": f"assumed the two sides are the same expression, though they "
                       f"have different coefficients of {var}"}
    else:
        out = {"one": f"solved as usual without noticing that the {var}-terms cancel",
               "none": "saw the variable terms cancel and stopped before comparing "
                       "the constants",
               "many": "saw the same coefficient on both sides and called the equation "
                       "an identity without comparing the constants"}
    if two == "Exactly 3" and terms == 3:
        out["two"] = "counted the terms rather than the solutions"
    elif two == "Exactly two":
        out["two"] = ("expected two solutions, as a quadratic equation can have; a "
                      "linear equation has at most one")
    else:
        out["two"] = ("expected more than one solution; a linear equation has at most "
                      "one")
    return out
