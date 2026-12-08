"""Wave m1 Bluebook kinds, the medium and hard ones.

Each template reproduces one or more Bluebook practice-test items that no
earlier template could, by their own numbers, and draws freely around them.
The mathematics of each mode is re-derived independently in `audit.py`.
"""

from __future__ import annotations

import math
import random
import re
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ..common import (MINUS, dec, num, pair, pick, point, poly_text, q, sig, text_item,
                      unambiguous, value_item)
from ..figures import plane_curve

__all__ = ["build_square", "abs_solve", "form_shows", "exp_doubling", "exp_fit",
           "exp_model_alt1", "factored_param", "quad_constants", "exp_constants",
           "exp_roman", "radical_must", "shift_rule"]


def _ctx(pool, rng, ctx):
    return pool[rng.randrange(len(pool))] if ctx is None else pool[ctx]


def _three(key, mistakes, signed=True):
    vals = {q(m.value) for m in mistakes if m.value is not None}
    vals.discard(q(key))
    if not signed:
        vals = {v for v in vals if v > 0}
    if len(vals) < 3:
        raise ItemError("fewer than three named wrong answers")
    return mistakes


def _round(v, places=0) -> Q:
    s = Q(10) ** places
    return Q(math.floor(q(v) * s + Q(1, 2)), s)


def _terminating(v) -> bool:
    d = q(v).denominator
    for p_ in (2, 5):
        while d % p_ == 0:
            d //= p_
    return d == 1


def _lin(x0) -> str:
    """The factor a zero gives: 7 -> 'x − 7', −3 -> 'x + 3'."""
    x0 = q(x0)
    return f"x {MINUS} {num(x0)}" if x0 > 0 else f"x + {num(-x0)}"


def _signed(v) -> str:
    v = q(v)
    return f" + {num(v)}" if v > 0 else (f" {MINUS} {num(-v)}" if v < 0 else "")


# ============================================ a square grown by its perimeter

def build_square(rng: random.Random, seed: int, *, d=None, unit=None,
                 wrongs=None) -> object:
    """Square Q's perimeter is d more than square P's; Q's area as a function of x."""
    unit = unit or rng.choice(["inches", "centimeters", "feet", "meters"])
    d = int(d if d is not None else rng.randrange(2, 60) * 4)
    if d % 4:
        raise ItemError("the side grows by a quarter of the perimeter")
    s = d // 4
    key = f"f(x) = (x + {s})²"
    pool = {
        "perimeter_side": ("added the whole perimeter difference to the side",
                           pair(f"f(x) = (x + {d})²", 1, d)),
        "times_quarter": ("multiplied the side by the perimeter difference",
                          pair(f"f(x) = ({d}x + {s})²", d, s)),
        "times_both": ("multiplied by the perimeter difference and added it",
                       pair(f"f(x) = ({d}x + {d})²", d, d)),
        "plain": ("left the side unchanged and added a quarter outside the square",
                  pair(f"f(x) = x² + {s}", 0, s)),
    }
    order = ["perimeter_side", "times_quarter", "times_both", "plain"]
    stem = (f"Square P has a side length of x {unit}. Square Q has a perimeter that is "
            f"{d} {unit} greater than the perimeter of square P. The function f gives "
            f"the area of square Q, in square {unit}. Which of the following defines f?")
    P = {"kind": "nlf_build_square", "d": d}
    return text_item("nlfunc.build_square", "an area from a grown perimeter", "medium",
                     seed, stem, key, sig(1, s), pick(pool, order, wrongs), rng, P,
                     f"A perimeter {d} greater means each side is {d}/4 = {s} longer, "
                     f"so f(x) = (x + {s})².")


# ======================================================= |x − kx| = value

def abs_solve(rng: random.Random, seed: int, *, k=None, m=None, target=None,
              wrongs=None) -> object:
    """f(x) = |x − kx|; which a makes f(m) − f(a) equal a printed number?"""
    k = int(k if k is not None else rng.randint(2, 9))
    m = int(m if m is not None else rng.randint(2, 9))
    fm = abs(m - k * m)
    if target is None:
        a_ = rng.randint(m + 1, m + 12)
        target = fm - (k - 1) * a_
    target = int(target)
    fa = fm - target
    if fa <= 0 or fa % (k - 1):
        raise ItemError("the value of a must be a whole number")
    key = q(fa // (k - 1))
    pool = {
        "input": ("gave the input already used", q(m)),
        "times_coef": (f"multiplied f({m}) = {fm} by {k - 1} instead of dividing "
                       f"f(a) by {k - 1}", q((k - 1) * fm)),
        "neg_kx": (f"evaluated only the {MINUS}{k}x term at x = {m} and gave that "
                   f"value", q(-k * m)),
        "value": ("gave the value of f(a) rather than a", q(fa)),
    }
    order = ["neg_kx", "input", "times_coef", "value"]
    mistakes = [mm for mm in pick(pool, order, wrongs) if q(mm.value) != -key]
    stem = (f"The function f is defined by f(x) = |x {MINUS} {k}x|. What value of a "
            f"satisfies f({m}) {MINUS} f(a) = {num(target)}?")
    P = {"kind": "nlf_abs_solve", "k": k, "m": m, "target": target}
    return value_item("nlfunc.abs_solve", "solving with an absolute value", "medium",
                      seed, stem, key, _three(key, mistakes), rng, P,
                      f"f({m}) = {fm}, so f(a) = {fa} and |{1 - k}a| = {fa} gives "
                      f"a = ±{num(key)}.")


# ============================================= which equivalent form shows it

def _sup_exp(s: int) -> str:
    table = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
    return "ˣ" if s == 0 else "ˣ" + (f"+{s}" if s > 0 else f"-{-s}").translate(table)


def _times_a(c) -> str:
    """c·a as printed: a, −a, or 3a."""
    return "a" if c == 1 else f"{MINUS}a" if c == -1 else f"{num(c)}a"


def form_shows(rng: random.Random, seed: int, *, mode=None, c0=None, base=None,
               style=None, a=None, r1=None, r2=None, name=None, letter=None,
               wrongs=None) -> object:
    """Four equivalent forms; only one shows the named value as a constant."""
    mode = mode or rng.choice(["f0", "f1", "f2", "quad"])

    if mode in ("f0", "f1", "f2"):
        n = int(mode[1])
        name = name or rng.choice(["f", "g", "h", "p"])
        letter = letter or ({0: "c", 1: "k"}.get(n) if name == "f" and n < 2
                            else rng.choice(["c", "k", "m", "d"]))
        base = q(base if base is not None else rng.choice(
            [Q(3, 2), Q(8, 5), Q(5, 4), Q(5, 2), Q(4, 5), Q(6, 5)]))
        c0 = q(c0 if c0 is not None else rng.randrange(4, 40) * base.numerator ** 2)
        style = style or rng.choice(["caret", "sup"])
        forms = {}
        for s_ in ((1, 0, -1, -2) if n < 2 else (0, -1, -2, -3)):
            coef = c0 / base ** s_
            if not _terminating(coef):
                raise ItemError("each printed coefficient must be an exact decimal")
            txt = dec(coef)
            if "." in txt and len(txt.split(".")[1]) > 4:
                raise ItemError("each printed coefficient must be a short decimal")
            expo = _sup_exp(s_) if style == "sup" else \
                ("^x" if s_ == 0 else f"^(x{'+' if s_ > 0 else MINUS}{abs(s_)})")
            forms[s_] = f"{name}(x) = {txt}({dec(base)}){expo}"
        key_s = -n
        key = forms[key_s]
        names = {1: "shift_plus1", 0: "shift0", -1: "shift_minus1", -2: "shift_minus2",
                 -3: "shift_minus3"}
        pool = {names[s_]: (f"chose the form that shows the value at x = {-s_}, not at "
                            f"x = {n}",
                            pair(forms[s_], s_)) for s_ in forms if s_ != key_s}
        stem = (f"For the exponential function {name}, the value of {name}({n}) is "
                f"{letter}, where {letter} is a constant. "
                + (f"Of the following equations that define the function {name}, "
                   f"which equation shows the value of {letter} as the coefficient or "
                   f"the base?" if n == 0 else
                   f"Which of the following equivalent forms of the function {name} "
                   f"shows the value of {letter} as the coefficient or the base?"))
        P = {"kind": "nlf_form_shows", "mode": mode, "n": n}
        return text_item("nlfunc.form_shows", "the form that shows a value", "medium",
                         seed, stem, key, sig(key_s), pick(pool, list(pool), wrongs),
                         rng, P, f"In {'a(b)^x' if n == 0 else f'a(b)^(x − {n})'} "
                                 f"the coefficient a is {name}({n}).")

    a = int(a if a is not None else rng.choice([-2, -3, -4, -5, -6, 2, 3, 4]))
    r1 = int(r1 if r1 is not None else rng.randint(-9, 8))
    r2 = int(r2 if r2 is not None else r1 + 2 * rng.randint(1, 4))
    if (r1 + r2) % 2 or r1 == r2 or 0 in (r1, r2):
        raise ItemError("the vertex must sit on whole numbers")
    h = (r1 + r2) // 2
    k = a * (h - r1) * (h - r2)
    std = poly_text([a * r1 * r2, -a * (r1 + r2), a])
    if h == 0:
        raise ItemError("the vertex form must show its shift")
    if h < 0:
        key = f"f(x) = {num(a)}(x + {-h})²{_signed(k)}"
    else:
        key = f"f(x) = {num(a)}(x {MINUS} {h})²{_signed(k)}"
    split = (f"f(x) = {poly_text([0, 0, a])} {_term(-a * r2)} {_term(-a * r1)} "
             f"{_const(a * r1 * r2)}")
    grouped = f"f(x) = {num(a)}x({_lin(r2)}){_coef_group(-a * r1, r2)}"
    fact = f"f(x) = {num(a)}({_lin(r2)})({_lin(r1)})"
    printed = {int(t) for txt in (split, grouped, fact)
               for t in re.findall(r"\d+", txt.split("=", 1)[1])}
    if abs(k) in printed:
        raise ItemError("another option would print the extreme value by coincidence")
    pool = {
        "split": ("chose the form with the middle term split, which shows no extreme "
                  "value",
                  pair(split, "split")),
        "grouped": ("chose the grouped form, which shows a common factor, not the "
                    "extreme",
                    pair(grouped, "grouped")),
        "factored": ("chose the fully factored form, which shows the zeros, not the "
                     "extreme",
                     pair(fact, "factored")),
    }
    what = "maximum" if a < 0 else "minimum"
    stem = (f"f(x) = {std} The function f is defined by the given equation. Which of "
            f"the following equivalent forms of the equation displays the {what} value "
            f"of the function as a constant or coefficient?")
    P = {"kind": "nlf_form_shows", "mode": "quad", "a": a, "r1": r1, "r2": r2}
    return text_item("nlfunc.form_shows", "the form that shows the extreme value",
                     "medium", seed, stem, key, sig("vertex", k),
                     pick(pool, ["split", "grouped", "factored"], wrongs), rng, P,
                     f"In vertex form the constant {num(k)} is the {what} value.")


def _term(c) -> str:
    c = q(c)
    return f"+ {num(c)}x" if c > 0 else f"{MINUS} {num(-c)}x"


def _const(c) -> str:
    c = q(c)
    return f"+ {num(c)}" if c > 0 else f"{MINUS} {num(-c)}"


def _coef_group(c, r2) -> str:
    c = q(c)
    return (f" + {num(c)}({_lin(r2)})" if c > 0 else f" {MINUS} {num(-c)}({_lin(r2)})")


# ============================================================ doubling

def exp_doubling(rng: random.Random, seed: int, *, mode=None, a=None, k=None, y0=None,
                 periods=None, fmt=None, wrongs=None) -> object:
    """A doubling (or halving) period: read it, write it, or run it backwards."""
    mode = mode or rng.choice(["time", "equation", "back", "eliminated"])

    if mode == "time":
        a = int(a if a is not None else rng.randrange(10, 90) * 1000)
        k = int(k if k is not None else rng.randrange(120, 900, 10))
        fmt = fmt or rng.choice(["mcq", "spr"])
        stem = (f"The function f(t) = {num(a)}(2)^(t/{k}) gives the number of bacteria "
                f"in a population t minutes after an initial observation. How much "
                f"time, in minutes, does it take for the number of bacteria in the "
                f"population to double?")
        pool = {"base": ("gave the base of the power", q(2)),
                "twice": ("doubled the period", q(2 * k)),
                "start": ("gave the starting number of bacteria", q(a))}
        P = {"kind": "nlf_exp_doubling", "mode": mode, "k": k}
        return value_item("nlfunc.exp_doubling", "reading a doubling time", "medium",
                          seed, stem, q(k), pick(pool, list(pool), wrongs), rng, P,
                          f"The exponent t/{k} grows by 1, doubling the count, every "
                          f"{k} minutes.", fmt=fmt, signed=False)

    if mode == "equation":
        a = int(a if a is not None else rng.randrange(200, 2000, 10))
        k = int(k if k is not None else rng.choice([5, 6, 8, 10, 12, 15, 20]))
        key = f"M(t) = {num(a)}(2)^(t/{k})"
        pool = {
            "halved": ("used one-half where the value doubles",
                       pair(f"M(t) = {num(a)}(1/2)^(t/{k})", Q(1, 2), k)),
            "recip_swap": ("swapped the factor and the period and inverted the base",
                           pair(f"M(t) = {num(a)}(1/{k})^(t/2)", Q(1, k), 2)),
            "swap": ("swapped the factor and the period",
                     pair(f"M(t) = {num(a)}({k})^(t/2)", k, 2)),
        }
        stem = (f"An investment account was opened with an initial value of ${num(a)}. "
                f"The value of the account doubled every {k} years. Which equation "
                f"represents the value of the account M(t), in dollars, t years after "
                f"the account was opened?")
        P = {"kind": "nlf_exp_doubling", "mode": mode, "a": a, "k": k}
        return text_item("nlfunc.exp_doubling", "writing a doubling model", "medium",
                         seed, stem, key, sig(2, k), pick(pool, list(pool), wrongs),
                         rng, P, f"The value is multiplied by 2 once every {k} years.")

    if mode == "back":
        k = int(k if k is not None else rng.choice([25, 30, 40, 50, 75]))
        periods = int(periods if periods is not None else rng.randint(2, 5))
        y1 = int(y0 if y0 is not None else rng.randrange(1900, 2000))
        start = y1 - k * periods
        a = int(a if a is not None else rng.randrange(1, 40) * 1000)
        final = a * 2 ** periods
        stem = (f"The population of the town of Smithville doubled every {k} years from "
                f"{start} to {y1}. The population of this town was {num(final)} in "
                f"{y1}. What was the population of this town in {start}?")
        mistakes = [Mis("halved only once", q(final) / 2),
                    Mis("divided by twice the number of doublings",
                        q(final) / (2 * periods)),
                    Mis("divided by the number of doublings", q(final) / periods)]
        P = {"kind": "nlf_exp_doubling", "mode": mode, "final": final,
             "periods": periods}
        return value_item("nlfunc.exp_doubling", "running a doubling backwards",
                          "medium", seed, stem, q(a), mistakes, rng, P,
                          f"{periods} doublings multiply by {2 ** periods}, so the "
                          f"population was {num(final)}/{2 ** periods} = {num(a)}.",
                          fmt="spr")

    rounds = int(periods if periods is not None else rng.randint(3, 5))
    m = int(a if a is not None else rng.randint(3, 20))
    n0 = m * 2 ** rounds
    key = f"p = {num(n0)}(1/2)^r"
    pool = {
        "last_half": ("started from the number left after the last round",
                      pair(f"p = {num(m)}(1/2)^r", m, Q(1, 2))),
        "last_double": ("started from the number left at the end and doubled",
                        pair(f"p = {num(m)}(2)^r", m, 2)),
        "double": ("doubled each round instead of halving",
                   pair(f"p = {num(n0)}(2)^r", n0, 2)),
    }
    stem = (f"There are {num(n0)} players in a tennis competition that includes "
            f"{rounds} rounds of matches. Each player in the competition will play a "
            f"match against another player in round 1. At the end of each round, the "
            f"player who loses the match is eliminated and the player who won the "
            f"match advances to the next round to play a match against another winning "
            f"player. Which equation gives the number of players, p, eliminated at the "
            f"end of round r, where r ≤ {rounds}?")
    P = {"kind": "nlf_exp_doubling", "mode": "eliminated", "n0": n0}
    return text_item("nlfunc.exp_doubling", "a halving count as an equation", "medium",
                     seed, stem, key, sig(n0, Q(1, 2)), pick(pool, list(pool), wrongs),
                     rng, P, f"Half of the {num(n0)} players lose in round 1, half of "
                     f"what is left in round 2, and so on: {key}.")


# ================================================ fitting an exponential

def exp_fit(rng: random.Random, seed: int, *, mode=None, a=None, r=None, n=None,
            who=None, ctx=None, wrongs=None) -> object:
    """An exponential from a balance after n years, or from a table of values."""
    mode = mode or rng.choice(["balance", "savings", "table"])

    if mode == "balance":
        a = q(a if a is not None else rng.randrange(100, 900) * 100)
        r = q(r if r is not None else Q(rng.randint(2, 8), 100))
        n = int(n if n is not None else rng.randint(5, 15))
        exact = a * (1 + r) ** n
        if not unambiguous(exact, Q(1, 100)):
            raise ItemError("the printed balance would sit on a half-cent")
        later = _round(exact, 2)
        gain = later - a
        A = f"${dec(a, 2)}"
        stem = (f"A company opens an account with an initial balance of {A}. The account "
                f"earns interest, and no additional deposits or withdrawals are made. "
                f"The account balance is given by an exponential function A, where A(t) "
                f"is the account balance, in dollars, t years after the account is "
                f"opened. The account balance after {n} years is ${dec(later, 2)}. Which "
                f"equation could define A?")

        def eq(head, base):
            return f"A(t) = {dec(head, 2)}({dec(base, 2)})^t"
        key = eq(a, 1 + r)
        pool = {
            "gain_factor": ("used the interest earned as the starting balance",
                            pair(eq(gain, 1 + r), gain, 1 + r)),
            "gain_rate": ("used the interest earned and the rate itself",
                          pair(eq(gain, r), gain, r)),
            "rate": ("used the rate itself as the growth factor",
                     pair(eq(a, r), a, r)),
        }
        P = {"kind": "nlf_exp_fit", "mode": mode, "a": [a.numerator, a.denominator],
             "later": [later.numerator, later.denominator], "n": n}
        return text_item("nlfunc.exp_fit", "an exponential from a later balance",
                         "medium", seed, stem, key, sig(a, 1 + r),
                         pick(pool, list(pool), wrongs), rng, P,
                         f"A(0) must be {A}, and {dec(a, 2)}({dec(1 + r, 2)})^{n} is "
                         f"about {dec(later, 2)}.")

    if mode == "savings":
        who = who or rng.choice(["Rosa", "Sara", "Malik", "Lena", "Tomas"])
        a = int(a if a is not None else rng.randrange(20, 90) * 10 + rng.randrange(10))
        r = q(r if r is not None else Q(rng.randrange(2, 40), 1000))
        table = [["Time (years)", "Total amount (dollars)"]]
        for t in range(3):
            table.append([str(t), dec(_round(a * (1 + r) ** t, 2), 2)])
        key = f"n = {num(a)}(1 + {dec(r)})^t"
        pool = {
            "start_in": ("put the starting amount inside the growth factor",
                         pair(f"n = (1 + {num(a)})^t", 1, 1 + a)),
            "no_start": ("left the starting amount out",
                         pair(f"n = (1 + {dec(r)})^t", 1, 1 + r)),
            "swap": ("put the rate in front and the starting amount inside",
                     pair(f"n = {dec(r)}(1 + {num(a)})^t", r, 1 + a)),
        }
        stem = (f"{who} opened a savings account at a bank. The table shows the "
                f"exponential relationship between the time t, in years, since {who} "
                f"opened the account and the total amount n, in dollars, in the "
                f"account. If {who} made no additional deposits or withdrawals, which "
                f"of the following equations best represents the relationship between t "
                f"and n?")
        P = {"kind": "nlf_exp_fit", "mode": mode, "a": a,
             "r": [r.numerator, r.denominator]}
        return text_item("nlfunc.exp_fit", "an exponential fitted to a table", "medium",
                         seed, stem, key, sig(a, 1 + r), pick(pool, list(pool), wrongs),
                         rng, P, f"The amount starts at {num(a)} and grows by a factor "
                         f"of 1 + {dec(r)} each year.", table=table)

    CTX = [dict(stem="The table shows the exponential relationship between the number "
                     "of years, x, since {who} started training in pole vault, and the "
                     "estimated height h(x), in meters, of her best pole vault for that "
                     "year. Which of the following functions best represents this "
                     "relationship, where x ≤ 4?", col="h(x)", a=(110, 160), r=(5, 15)),
           dict(stem="The table shows the exponential relationship between the number "
                     "of weeks, x, since {who} planted a pumpkin, and the estimated mass "
                     "h(x), in kilograms, of the pumpkin. Which of the following "
                     "functions best represents this relationship, where x ≤ 4?",
                col="h(x)", a=(120, 300), r=(20, 45))]
    d = _ctx(CTX, rng, ctx)
    who = who or rng.choice(["Hana", "Ines", "Priya", "Grace"])
    a = q(a if a is not None else Q(rng.randrange(*d["a"]), 100))
    r = q(r if r is not None else Q(rng.randrange(*d["r"]), 100))
    if a == 1 + r or a - 1 <= 0:
        raise ItemError("the start and the factor must print differently")
    table = [["x", d["col"]]] + [[str(x), dec(_round(a * (1 + r) ** x, 2), 2)]
                                 for x in (0, 2, 4)]

    def eq(head, base):
        return f"h(x) = {dec(head)}({dec(base)})^x"
    key = eq(a, 1 + r)
    pool = {
        "swap_minus": ("swapped the start and the factor, then subtracted 1",
                       pair(eq(1 + r, a - 1), 1 + r, a - 1)),
        "swap": ("swapped the start and the factor", pair(eq(1 + r, a), 1 + r, a)),
        "rate": ("used the rate itself as the factor", pair(eq(a, r), a, r)),
    }
    stem = d["stem"].format(who=who)
    P = {"kind": "nlf_exp_fit", "mode": "table", "a": [a.numerator, a.denominator],
         "r": [r.numerator, r.denominator]}
    return text_item("nlfunc.exp_fit", "an exponential fitted to a table", "medium",
                     seed, stem, key, sig(a, 1 + r), pick(pool, list(pool), wrongs),
                     rng, P, f"h(0) = {dec(a)}, and each "
                     f"{'week' if 'weeks' in d['stem'] else 'year'} multiplies by "
                     f"{dec(1 + r)}.", table=table)


# ============================================ a percent rise as a model

GROWTH_CTX = [
    dict(stem="At the time that an article was first featured on the home page of a "
              "news website, there were {a} comments on the article. An exponential "
              "model estimates that at the end of each hour after the article was "
              "first featured on the home page, the number of comments on the article "
              "had increased by {pct} of the number of comments on the article at the "
              "end of the previous hour. Which of the following equations best "
              "represents this model, where C is the estimated number of comments on "
              "the article t hours after the article was first featured on the home "
              "page and t ≤ 4?", lhs="C = "),
    dict(stem="When an online petition was posted, it had {a} signatures. A model "
              "estimates that at the end of each day after the petition was posted, "
              "the number of signatures had increased by {pct} of the number of "
              "signatures at the end of the previous day. Which equation best "
              "represents this model, where S is the estimated number of signatures t "
              "days after the petition was posted and t ≤ 5?", lhs="S = "),
    dict(stem="A video had {a} views when it was shared on a school's website. A model "
              "estimates that at the end of each hour after it was shared, the number "
              "of views had increased by {pct} of the number of views at the end of "
              "the previous hour. Which equation best represents this model, where V "
              "is the estimated number of views t hours after the video was shared and "
              "t ≤ 6?", lhs="V = "),
]


def exp_model_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, r=None,
                   wrongs=None) -> object:
    """A rise of more than 100% per period, written as an exponential model."""
    d = _ctx(GROWTH_CTX, rng, ctx)
    a = int(a if a is not None else rng.randrange(12, 90))
    r = q(r if r is not None else Q(rng.randrange(110, 300, 10), 100))
    if (r * 10).denominator != 1:
        raise ItemError("the rate must print to one decimal place")
    if r == 2 or r == 1:
        raise ItemError("a rate that is a whole multiple confuses two options")

    def eq(base):
        return f"{d['lhs']}{num(a)}({dec(base)})^t"
    key = eq(1 + r)
    pool = {
        "raw_rate": ("used the percent itself as the growth factor", pair(eq(r), r)),
        "whole": (f"wrote {num(r * 100)}% as {dec(r)} and then dropped its decimal "
                  f"point", pair(eq(r * 10), r * 10)),
        "small": ("moved the decimal point one place too far before adding 1",
                  pair(eq(1 + r / 10), 1 + r / 10)),
    }
    pct = f"{num(r * 100)}%"
    stem = d["stem"].format(a=num(a), pct=pct)
    P = {"kind": "nlf_exp_model_alt1", "a": a, "r": [r.numerator, r.denominator]}
    return text_item("nlfunc.exp_model_alt1", "an exponential model from a percent rise",
                     "medium", seed, stem, key, sig(1 + r), pick(pool, list(pool), wrongs),
                     rng, P, f"A rise of {pct} multiplies by 1 + {dec(r)} = {dec(1 + r)}.")


# ======================================== a constant from a point on the graph

def factored_param(rng: random.Random, seed: int, *, p=None, z=None,
                   wrongs=None) -> object:
    """g(x) = (x + p)(t − x) passes through (z, 0); what is g(0)?"""
    p = int(p if p is not None else rng.randint(2, 20))
    z = int(z if z is not None else rng.randint(2, 30))
    if z == -p:
        raise ItemError("the point must fix t")
    key = q(p * z)
    stem = (f"The function g is defined by g(x) = (x + {p})(t {MINUS} x), where t is a "
            f"constant. In the xy-plane, the graph of y = g(x) passes through the point "
            f"({z}, 0). What is the value of g(0)?")
    mistakes = [Mis("added p and t instead of multiplying", q(p + z)),
                Mis("used the opposite sign for t", q(-p * z)),
                Mis("gave the value of t", q(z))]
    P = {"kind": "nlf_factored_param", "p": p, "z": z}
    return value_item("nlfunc.factored_param", "a constant from a point on the graph",
                      "medium", seed, stem, key, mistakes, rng, P,
                      f"g({z}) = 0 and x + {p} ≠ 0 there, so t = {z} and "
                      f"g(0) = {p} · {z} = {num(key)}.", fmt="spr")


# ===================================================== quadratic constants

def quad_constants(rng: random.Random, seed: int, *, mode=None, h=None, k=None, j=None,
                   down=None, r1=None, r2=None, A=None, depth=None, t=None, m=None,
                   x3=None, wrongs=None) -> object:
    """A quadratic's constants pinned down by its vertex, zeros, graph or table."""
    mode = mode or rng.choice(["vertex_sum", "zeros_sum", "graph_bc", "seal", "table"])

    if mode == "vertex_sum":
        h = int(h if h is not None else rng.choice([v for v in range(-9, 12) if v != 1]))
        k = int(k if k is not None else -rng.randint(5, 30))
        j = int(j if j is not None else rng.randint(1, 5))
        down = int(down if down is not None else rng.randint(2, 8))
        if h == 1 or down == abs(h) or len({k + j, k, k - abs(h), k - down}) < 4:
            raise ItemError("the four options must differ")
        stem = (f"In the xy-plane, a parabola has vertex ({h}, {num(k)}) and intersects "
                f"the x-axis at two points. If the equation of the parabola is written "
                f"in the form y = ax² + bx + c, where a, b, and c are constants, which "
                f"of the following could be the value of a + b + c?")
        pool = {"vertex_y": ("took a + b + c to be the vertex's y-coordinate", q(k)),
                # k - |h|: subtracting h when h > 0, adding it when h < 0
                "minus_h": (("subtracted the vertex's x-coordinate from its y-coordinate"
                             if h > 0 else
                             "added the vertex's x-coordinate to its y-coordinate"),
                            q(k - abs(h))),
                "downward": ("assumed the parabola opens downward, so its value at "
                             "x = 1 is below the vertex", q(k - down))}
        P = {"kind": "nlf_quad_constants", "mode": mode, "h": h, "k": k, "j": j}
        return value_item("nlfunc.quad_constants", "a + b + c from the vertex", "hard",
                          seed, stem, q(k + j), pick(pool, list(pool), wrongs), rng, P,
                          f"a + b + c is the value at x = 1; the parabola opens upward "
                          f"from a vertex below the axis, so it exceeds {num(k)}.")

    if mode == "zeros_sum":
        r1 = int(r1 if r1 is not None else rng.randint(2, 12))
        r2 = int(r2 if r2 is not None else -rng.randint(1, 9))
        S = r1 + r2
        if S in (0, 1) or abs(S) > 9:
            raise ItemError("the sum of the zeros must make a + b move")
        key = q(2 * (1 - S))
        pool = {"a_one": ("took a = 1, which the stem rules out", q(1 - S)),
                "sum": ("gave the sum of the zeros", q(S)),
                "flip": ("took a = 1 and used the wrong sign for b", q(1 + S))}
        stem = (f"The function f is defined by f(x) = ax² + bx + c, where a, b, and c "
                f"are constants. The graph of y = f(x) in the xy-plane passes through the "
                f"points ({num(r1)}, 0) and ({num(r2)}, 0). If a is an integer greater than 1, "
                f"which of the following could be the value of a + b?")
        mistakes = [mm for mm in pick(pool, list(pool), wrongs)
                    if not (q(mm.value) / (1 - S)).denominator == 1
                    or q(mm.value) / (1 - S) < 2]
        P = {"kind": "nlf_quad_constants", "mode": mode, "r1": r1, "r2": r2}
        return value_item("nlfunc.quad_constants", "a + b from the zeros", "hard", seed,
                          stem, key, _three(key, mistakes), rng, P,
                          f"f(x) = a(x {MINUS} {r1})(x {'+' if r2 < 0 else MINUS} "
                          f"{abs(r2)}) gives b = {_times_a(-S)}, so a + b = "
                          f"{_times_a(1 - S)}; "
                          f"a = 2 gives {num(key)}.")

    if mode == "graph_bc":
        A = int(A if A is not None else rng.choice([1, 2, 3]))
        h = int(h if h is not None else rng.choice([-3, -2, -1, 1, 2, 3]))
        c = int(k if k is not None else rng.randint(-8, 4))
        b = -2 * A * h
        vy = c - A * h * h
        if c == 0 or vy < -14 or vy > 6:
            raise ItemError("the drawn vertex must fit the window")

        def fnc(x, A=A, b=b, c=c):
            return A * x * x + b * x + c

        lo, hi = min(vy - 2, -2), max(c + 4, 4)
        fig = plane_curve([fnc], h - 5, h + 5, lo, hi, xlabel_every=1, ylabel_every=2,
                          dots=[(h, vy), (0, c), (2 * h, c)])
        stem = (f"The graph of y = {A if A != 1 else ''}x² + bx + c is shown, where b "
                f"and c are constants. What is the value of bc?")
        mistakes = [Mis("added b and c instead of multiplying", q(b + c)),
                    Mis("used the opposite sign for b", q(-b * c)),
                    Mis("used the vertex's y-coordinate as c", q(b * vy))]
        P = {"kind": "nlf_quad_constants", "mode": mode, "A": A, "h": h, "c": c}
        return value_item("nlfunc.quad_constants", "constants read off a parabola",
                          "hard", seed, stem, q(b * c), mistakes, rng, P,
                          f"The y-intercept gives c = {c}; the vertex at x = {h} gives "
                          f"b = {MINUS}2({A})({h}) = {b}; bc = {b * c}.", fmt="spr",
                          figure=fig)

    if mode == "seal":
        depth = q(depth if depth is not None else Q(rng.randrange(800, 4000), 10))
        p = int(h if h is not None else rng.randint(3, 9))
        t = int(t if t is not None else rng.randint(p + 1, 2 * p - 1))
        exact = depth * (1 - Q((t - p) ** 2, p * p))
        if not unambiguous(exact, 1):
            raise ItemError("the depth would round from a half-meter")
        key = _round(exact)
        stem = (f"The quadratic function g models the depth, in meters, below the "
                f"surface of the water of a seal t minutes after the seal entered the "
                f"water during a dive. The function estimates that the seal reached its "
                f"maximum depth of {dec(depth)} meters {p} minutes after it entered the "
                f"water and then reached the surface of the water {2 * p} minutes after "
                f"it entered the water. Based on the function, what was the estimated "
                f"depth, to the nearest meter, of the seal {t} minutes after it entered "
                f"the water?")
        mistakes = [Mis("scaled the depth linearly with the time left",
                        _round(depth * Q(2 * p - t, p))),
                    Mis("subtracted the square of the minutes past the deepest point",
                        _round(depth - (t - p) ** 2))]
        P = {"kind": "nlf_quad_constants", "mode": mode,
             "depth": [depth.numerator, depth.denominator], "p": p, "t": t}
        return value_item("nlfunc.quad_constants", "a value from a vertex and a zero",
                          "hard", seed, stem, key, mistakes, rng, P,
                          f"g(t) = {dec(depth)}(1 {MINUS} ((t {MINUS} {p})/{p})²), so "
                          f"g({t}) ≈ {num(key)}.", fmt="spr")

    r1 = int(r1 if r1 is not None else rng.randint(5, 30))
    r2 = int(r2 if r2 is not None else r1 + rng.randint(2, 8))
    m = int(m if m is not None else -rng.randint(2, 12))
    x3 = int(x3 if x3 is not None else r2 + rng.randint(1, 4))
    n = (x3 - r1) * (x3 - r2) + m
    if m == 0 or n == 0 or m % 2 or n == x3:
        raise ItemError("the table values must make distinct options")
    table = [["x", str(r1), str(r2), str(x3)],
             ["f(x)", num(m), num(m), num(n)]]

    def eq(p_, q_, c):
        return f"f(x) = ({_lin(p_)})({_lin(q_)}){_signed(c)}"
    key = eq(r1, r2, m)
    pool = {
        "half_sign": ("halved the constant and changed its sign",
                      pair(eq(r1, r2, -m // 2), r1, r2, -m // 2)),
        "point_plus": (f"used the last column's x = {x3} and f(x) = {num(n)} as the zeros "
                       f"and added {x3}", pair(eq(n, x3, x3), n, x3, x3)),
        "point_minus": (f"used the last column's x = {x3} and f(x) = {num(n)} as the "
                        f"zeros and subtracted {x3}", pair(eq(n, x3, -x3), n, x3, -x3)),
    }
    stem = ("For the quadratic function f, the table shows three values of x and their "
            "corresponding values of f(x). Which equation defines f?")
    P = {"kind": "nlf_quad_constants", "mode": "table", "r1": r1, "r2": r2, "m": m}
    return text_item("nlfunc.quad_constants", "a quadratic from a table", "hard", seed,
                     stem, key, sig(r1, r2, m), pick(pool, list(pool), wrongs), rng, P,
                     f"f({r1}) = f({r2}) = {num(m)}, so f(x) {MINUS} ({num(m)}) is "
                     f"zero at {r1} and {r2}.", table=table)


# ================================================== exponential constants

def exp_constants(rng: random.Random, seed: int, *, mode=None, a=None, b=None, e=None,
                  C=None, n=None, p=None, qq=None, A=None, r=None,
                  wrongs=None) -> object:
    """Constants of an exponential from printed conditions."""
    mode = mode or rng.choice(["sum", "next_value", "months"])

    if mode == "sum":
        a = int(a if a is not None else rng.randint(2, 9))
        b = int(b if b is not None else -rng.randint(2, 40))
        e = int(e if e is not None else rng.choice([2, 2, 3]))
        v1 = a ** e + b
        stem = (f"The function f is defined by f(x) = a^x + b, where a and b are "
                f"constants and a > 0. In the xy-plane, the graph of y = f(x) has a "
                f"y-intercept at (0, {num(1 + b)}) and passes through the point "
                f"({e}, {num(v1)}). What is the value of a + b?")
        mistakes = [Mis("used the y-intercept's value as b", q(a + 1 + b)),
                    Mis("subtracted instead of adding", q(a - b)),
                    Mis("gave the value of b", q(b))]
        P = {"kind": "nlf_exp_constants", "mode": mode, "y0": 1 + b, "e": e, "v1": v1}
        return value_item("nlfunc.exp_constants", "constants from two points", "hard",
                          seed, stem, q(a + b), mistakes, rng, P,
                          f"f(0) = 1 + b gives b = {b}; a^{e} = {v1} {MINUS} ({b}) = "
                          f"{a ** e} gives a = {a}.", fmt="spr")

    if mode == "next_value":
        C = int(C if C is not None else rng.randint(2, 40))
        a = int(a if a is not None else rng.randint(2, 6))
        n = int(n if n is not None else rng.choice([2, 3]))
        V = C * a ** n
        if C * a ** (n + 1) > 99999:
            raise ItemError("a grid-in answer is at most five digits")
        stem = (f"The exponential function g is defined by g(x) = {C} · a^x, where a is a "
                f"positive constant. If g({n}) = {num(V)}, what is the value of "
                f"g({n + 1})?")
        mistakes = [Mis("added the base instead of multiplying by it", q(V + a)),
                    Mis("multiplied by the coefficient instead of the base", q(V * C)),
                    Mis("gave the base a", q(a))]
        P = {"kind": "nlf_exp_constants", "mode": mode, "C": C, "n": n, "V": V}
        return value_item("nlfunc.exp_constants", "the next value of an exponential",
                          "hard", seed, stem, q(C * a ** (n + 1)), mistakes, rng, P,
                          f"a^{n} = {num(V)}/{C} = {a ** n}, so a = {a} and "
                          f"g({n + 1}) = {num(V)} · {a}.", fmt="spr")

    A = int(A if A is not None else rng.randrange(100, 900, 10))
    r = q(r if r is not None else Q(rng.randint(2, 9), 100))
    p = int(p if p is not None else rng.choice([2, 3, 4, 6]))
    qq = int(qq if qq is not None else rng.choice([2, 3, 4, 6]))
    key = Q(12 * qq, p)
    if p == qq or key.denominator != 1 or len({key, 12, Q(12 * p, qq), 12 * p}) < 4:
        raise ItemError("the period must be a whole, distinct number of months")
    if p % qq == 0:
        raise ItemError("a whole-number fraction like 6/2 would never be printed as one")
    stem = (f"P(t) = {A}({dec(1 + r, 2)})^(({p}/{qq})t) The function P models the "
            f"population, in thousands, of a certain city t years after 2003. According "
            f"to the model, the population is predicted to increase by "
            f"{num(100 * r)}% every n months. What is the value of n?")
    pool = {"year": ("took the rise to happen once a year", q(12)),
            "inverted": ("multiplied 12 by the fraction instead of dividing",
                         Q(12 * p, qq)),
            "numerator": ("multiplied 12 by the numerator of the fraction",
                          q(12 * p))}
    P = {"kind": "nlf_exp_constants", "mode": "months", "p": p, "q": qq}
    return value_item("nlfunc.exp_constants", "how often a model rises by its percent",
                      "hard", seed, stem, key, pick(pool, list(pool), wrongs), rng, P,
                      f"The exponent rises by 1 when t rises by {num(Q(qq, p))} years, "
                      f"which is "
                      f"{num(key)} months.", signed=False)


# ===================================================== I and II questions

ROMAN = {(True, False): "I only", (False, True): "II only", (True, True): "I and II",
         (False, False): "Neither I nor II"}


def _roman_pool(key, has=None, accept=None, reject=None):
    """The three wrong combinations, each named by the mistake that gives it.

    `accept[i]` is the mistake that wrongly counts statement i in, `reject[i]`
    the one that wrongly leaves it out; an option is named by the mistakes on
    the statements it gets wrong.
    """
    combos = {v: k for k, v in ROMAN.items()}
    out = {}
    for t in ROMAN.values():
        if t == key:
            continue
        said = combos[t]
        parts = [(accept if said[i] else reject)[i] for i in range(2) if said[i] != has[i]]
        out[t] = (" and ".join(parts), pair(t, int(said[0]), int(said[1])))
    return out


def exp_roman(rng: random.Random, seed: int, *, mode=None, kinds=None, nums=None,
              wrongs=None) -> object:
    """Two equations, I and II: which have the property the stem names?"""
    mode = mode or rng.choice(["min_at", "display_max", "y_display"])

    if mode == "min_at":
        c = int(nums[0] if nums else rng.randint(2, 9))
        kinds = kinds or [rng.choice(["exp_shift", "exp_coef", "quad_up", "quad_down"])
                          for _ in range(2)]
        vals = list(nums[1:]) if nums else [rng.randint(2, 9) for _ in range(4)]

        def text(name, kind, u, w):
            if kind == "exp_shift":
                return f"{name}(x) = {MINUS}{u}({w})^x {MINUS} {c}"
            if kind == "exp_coef":
                return f"{name}(x) = {MINUS}{c}({w})^x"
            if kind == "quad_up":
                return f"{name}(x) = (x {MINUS} {u})² {MINUS} {c}"
            return f"{name}(x) = {MINUS}(x {MINUS} {u})² {MINUS} {c}"
        one = text("f", kinds[0], vals[0], vals[1])
        two = text("g", kinds[1], vals[2], vals[3])
        has = (kinds[0] == "quad_up", kinds[1] == "quad_up")

        def wrong_in(name, kind):
            if kind == "exp_shift":
                return (f"took the {MINUS}{c} in {name} for a minimum, but {name}(x) stays "
                        f"below {MINUS}{c} and has no minimum")
            if kind == "exp_coef":
                return (f"took the coefficient {MINUS}{c} in {name} for a minimum, but "
                        f"{name} decreases without bound and has no minimum")
            return (f"took the maximum of {name}, {MINUS}{c}, for a minimum, though "
                    f"{name} opens downward")
        accept = [wrong_in("f", kinds[0]), wrong_in("g", kinds[1])]
        reject = [f"missed that (x {MINUS} {u})² {MINUS} {c} is least, {MINUS}{c}, at "
                  f"x = {u}" for u in (vals[0], vals[2])]
        stem = (f"Which of the following functions has(have) a minimum value at "
                f"{MINUS}{c}? I. {one} II. {two}")
        P = {"c": c}
    elif mode == "display_max":
        kinds = kinds or [rng.choice(["grow_const", "decay", "decay_const", "grow"])
                          for _ in range(2)]
        vals = list(nums) if nums else None

        def text(name, kind, i):
            if vals:
                A, B, C = vals[3 * i: 3 * i + 3]
            else:
                A = rng.randint(4, 40)
                B = Q(rng.randrange(105, 150), 100) if kind.startswith("grow") \
                    else Q(rng.randrange(40, 95), 100)
                C = rng.randint(5, 60)
            A, B, C = q(A), q(B), q(C)
            shown.append((name, kind, A, C))
            body = f"{name}(x) = {num(A)}({dec(B)})^x"
            if kind.endswith("const"):
                body += f" + {num(C)}"
            return body
        shown = []
        one, two = text("f", kinds[0], 0), text("g", kinds[1], 1)
        has = (kinds[0] == "decay", kinds[1] == "decay")

        def wrong_in(name, kind, A, C):
            if kind.startswith("grow"):
                return (f"took a number printed in {name} for its maximum, but {name} "
                        f"keeps growing for x ≥ 0")
            return (f"took {num(A)} in {name} for its maximum, forgetting to add "
                    f"{num(C)}: {name}(0) = {num(A)} + {num(C)}")
        accept = [wrong_in(*t) for t in shown]
        reject = [f"missed that {name} decreases, so its maximum is {name}(0) = "
                  f"{num(A)}, the coefficient" for name, _, A, _ in shown]
        stem = (f"The functions f and g are defined by the given equations, where "
                f"x ≥ 0. Which of the following equations displays, as a constant or "
                f"coefficient, the maximum value of the function it defines, where "
                f"x ≥ 0? I. {one} II. {two}")
        P = {}
    else:
        B = q(nums[0] if nums else rng.choice([Q(22, 10), Q(15, 10), Q(3), Q(18, 10)]))
        kinds = kinds or [rng.choice(["inner", "outer", "shifted"]) for _ in range(2)]
        names = {"inner": "a({B}^x + {L})", "outer": "a({B})^x + {L}",
                 "shifted": "a({B}^x {MINUS} 1) + {L}"}
        letters = ["k", "m"]
        one = f"g(x) = " + names[kinds[0]].format(B=dec(B), L=letters[0], MINUS=MINUS)
        two = f"h(x) = " + names[kinds[1]].format(B=dec(B), L=letters[1], MINUS=MINUS)
        if kinds[0] == kinds[1]:
            raise ItemError("the two forms must differ")
        has = (kinds[0] == "shifted", kinds[1] == "shifted")

        def wrong_in(name, kind, L):
            at0 = f"a(1 + {L})" if kind == "inner" else f"a + {L}"
            return f"took {L} in {name} for the y-intercept, but {name}(0) = {at0}"
        accept = [wrong_in("g", kinds[0], "k"), wrong_in("h", kinds[1], "m")]
        reject = [f"missed that {dec(B)}^x {MINUS} 1 is 0 at x = 0, so {name}(0) = {L}"
                  for name, L in (("g", "k"), ("h", "m"))]
        stem = (f"The function f is defined by f(x) = a({dec(B)}^x + {dec(B)}^b), where "
                f"a and b are integer constants and 0 < a < b. The functions g and h are "
                f"equivalent to function f, where k and m are constants. Which of the "
                f"following equations displays the y-coordinate of the y-intercept of "
                f"the graph of y = f(x) in the xy-plane as a constant or coefficient? "
                f"I. {one} II. {two}")
        P = {}
    key = ROMAN[has]
    P = {"kind": "nlf_exp_roman", "mode": mode, "kinds": list(kinds), **P}
    return text_item("nlfunc.exp_roman", "which equations have the property", "hard",
                     seed, stem, key, sig(int(has[0]), int(has[1])),
                     pick(_roman_pool(key, has, accept, reject),
                          [t for t in ROMAN.values() if t != key],
                          wrongs), rng, P,
                     f"Checking each equation in turn gives {key}.")


# ====================================================== a√(x + b)

def radical_must(rng: random.Random, seed: int, *, p=None, qv=None, neg=None,
                 wrongs=None) -> object:
    """f(x) = a√(x + b) through (−p, 0), with the sign of f(q) printed."""
    p = int(p if p is not None else rng.randint(2, 30))
    qv = int(qv if qv is not None else rng.randint(-p + 1, 40))
    neg = rng.choice([True, False]) if neg is None else neg
    if qv <= -p:
        raise ItemError("f must be defined at the printed input")
    sign = "<" if neg else ">"
    stem = (f"The function f is defined by f(x) = a√(x + b), where a and b are "
            f"constants. In the xy-plane, the graph of y = f(x) passes through the "
            f"point ({MINUS}{p}, 0), and f({num(qv)}) {sign} 0. Which of the following "
            f"must be true?")
    if neg:
        key = "a < b"
        pool = {"f0_pos": ("took f(0) to be b itself", pair(f"f(0) = {p}", "f0", p)),
                "f0_neg": ("took f(0) to be −b", pair(f"f(0) = {MINUS}{p}", "f0", -p)),
                "a_big": ("took a to be the larger constant", pair("a > b", "gt"))}
        key_sig = sig("lt")
    else:
        key = "a > 0"
        pool = {"a_neg": ("read the sign of a the wrong way round",
                          pair("a < 0", "aneg")),
                "b_neg": ("used the x-coordinate of the point as b",
                          pair("b < 0", "bneg")),
                "f0_val": ("took f(0) to be b itself", pair(f"f(0) = {p}", "f0", p))}
        key_sig = sig("apos")
    P = {"kind": "nlf_radical_must", "p": p, "neg": bool(neg)}
    return text_item("nlfunc.radical_must", "what a radical's constants must satisfy",
                     "hard", seed, stem, key, key_sig, pick(pool, list(pool), wrongs),
                     rng, P, f"f({MINUS}{p}) = 0 forces b = {p} > 0, and the sign of "
                     f"f({qv}) is the sign of a.")


# ================================================ shifting a polynomial

def shift_rule(rng: random.Random, seed: int, *, mode=None, roots=None, c=None,
               shift=None, a=None, h=None, k=None, B=None, C=None,
               wrongs=None) -> object:
    """Zeros, vertices and values of a shifted function."""
    mode = mode or rng.choice(["input_sub", "shift_right", "vertex_shift", "up_value",
                               "graph_rule"])

    if mode == "input_sub":
        r1, r2 = (roots or (rng.randint(1, 9), -rng.randint(1, 9)))
        c = int(c if c is not None else rng.randint(2, 12))
        zs = [0, r1, r2]
        key = q(3 * c - sum(zs))
        stem = (f"The function g is defined by g(x) = x({_lin(r1)})({_lin(r2)})². The "
                f"value of g({c} {MINUS} w) is 0, where w is a constant. What is the sum "
                f"of all possible values of w?")
        mistakes = [Mis("counted the repeated zero twice", q(4 * c - sum(zs) - r2)),
                    Mis("added the zeros instead of the values of w", q(sum(zs))),
                    Mis("used w = c + zero instead of c − zero", q(3 * c + sum(zs)))]
        P = {"kind": "nlf_shift_rule", "mode": mode, "zeros": zs, "c": c}
        return value_item("nlfunc.shift_rule", "zeros after a substitution", "hard",
                          seed, stem, key, mistakes, rng, P,
                          f"{c} {MINUS} w must be 0, {r1} or {r2}.", fmt="spr")

    if mode == "shift_right":
        zs = sorted(roots or rng.sample(range(-9, 0), 3))
        shift = int(shift if shift is not None else rng.choice([1, 2, 3]))
        S = sum(zs)
        key = q(S + 3 * shift)
        body = "".join(f"({_lin(z)})" for z in zs)
        stem = (f"Function f is defined by f(x) = {body}. Function g is defined by "
                f"g(x) = f(x {MINUS} {shift}). The graph of y = g(x) in the xy-plane has "
                f"x-intercepts at (a, 0), (b, 0), and (c, 0), where a, b, and c are "
                f"distinct constants. What is the value of a + b + c?")
        pool = {"left": ("shifted the zeros left instead of right", q(S - 3 * shift)),
                "once": ("changed the signs of the zeros and shifted the sum once",
                         q(-S - shift)),
                "flip_left": ("changed the signs and shifted the zeros left",
                              q(-(S - 3 * shift)))}
        mistakes = _three(key, [mm for mm in pick(pool, list(pool), wrongs)])
        P = {"kind": "nlf_shift_rule", "mode": mode, "zeros": zs, "shift": shift}
        return value_item("nlfunc.shift_rule", "zeros of a shifted cubic", "hard", seed,
                          stem, key, mistakes, rng, P,
                          f"Each zero moves {shift} to the right.")

    if mode == "vertex_shift":
        a = int(a if a is not None else rng.randint(1, 6))
        h = int(h if h is not None else rng.randint(-12, 12))
        k = int(k if k is not None else rng.randint(-30, 300))
        shift = int(shift if shift is not None else rng.randint(2, 9))
        if h in (0, -shift, shift) or h - shift == -h:
            raise ItemError("the options must differ")
        std = poly_text([a * h * h + k, -2 * a * h, a])
        stem = (f"f(x) = {std} The function g is defined by g(x) = f(x + {shift}). For "
                f"what value of x does g(x) reach its minimum?")
        key = q(h - shift)
        pool = {"same": ("gave the vertex of f rather than of g", q(h)),
                "shift": ("gave the shift itself", q(-shift)),
                "wrong_way": ("shifted the vertex the wrong way", q(h + shift))}
        P = {"kind": "nlf_shift_rule", "mode": mode, "a": a, "h": h, "shift": shift}
        return value_item("nlfunc.shift_rule", "the vertex of a shifted quadratic",
                          "hard", seed, stem, key, pick(pool, list(pool), wrongs), rng,
                          P, f"f is least at x = {h}; g(x) = f(x + {shift}) is least "
                          f"where x + {shift} = {h}.")

    if mode == "up_value":
        zs = list(roots or rng.sample([v for v in range(-9, 10) if v], 3))
        k = int(k if k is not None else rng.randint(2, 12))
        f0 = (-zs[0]) * (-zs[1]) * (-zs[2])
        body = "".join(f"({_lin(z)})" for z in zs)
        stem = (f"The function f is defined by f(x) = {body}. In the xy-plane, the graph "
                f"of y = g(x) is the result of translating the graph of y = f(x) up {k} "
                f"units. What is the value of g(0)?")
        mistakes = [Mis("translated down instead of up", q(f0 - k)),
                    Mis("gave f(0) without the translation", q(f0)),
                    Mis("changed the sign of f(0)", q(-f0 + k))]
        P = {"kind": "nlf_shift_rule", "mode": mode, "zeros": zs, "k": k}
        return value_item("nlfunc.shift_rule", "a value of a translated function",
                          "medium", seed, stem, q(f0 + k), mistakes, rng, P,
                          f"f(0) = {f0}, and the translation adds {k}.", fmt="spr")

    B = int(B if B is not None else rng.choice([2, 3]))
    C = int(C if C is not None else rng.randint(5, 10))
    k = int(k if k is not None else rng.randint(2, 6))
    if C - 2 * k == C - k or C - 1 == C - k or C - 2 * k in (C - 1, C):
        raise ItemError("the options must differ")

    def fnc(x, B=B, C=C):
        return -B ** x + C

    fig = plane_curve([fnc], -1, 5, -4, C + 1, xlabel_every=1, ylabel_every=2)

    def eq(v):
        return f"f(x) = {MINUS}{B}^x{_signed(v)}"
    key = eq(C - k)
    pool = {"twice": ("subtracted the shift twice", pair(eq(C - 2 * k), C - 2 * k)),
            "intercept": ("used the drawn y-intercept as the constant",
                          pair(eq(C - 1), C - 1)),
            "drawn": ("used the drawn graph's own constant", pair(eq(C), C))}
    stem = f"The graph of y = f(x) + {k} is shown. Which equation defines function f?"
    P = {"kind": "nlf_shift_rule", "mode": "graph_rule", "C": C, "k": k, "B": B}
    return text_item("nlfunc.shift_rule", "undoing a drawn vertical shift", "hard",
                     seed, stem, key, sig(C - k), pick(pool, list(pool), wrongs), rng,
                     P, f"The drawn curve is {MINUS}{B}^x + {C}, so f is {k} lower.",
                     figure=fig)
