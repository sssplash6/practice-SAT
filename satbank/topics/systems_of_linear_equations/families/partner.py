"""The second equation of a system, chosen to give a stated solution set
(Bluebook practice tests).

`partner_equation` prints one equation and asks which other equation gives the
system infinitely many solutions, no solution, or at least one, in three shapes:
  * scaled (easy for infinitely many, medium for no solution): y = 6x + 3
    against four ways of multiplying it by 2, only one of which multiplies every
    term, as in 2(y) = 2(6x + 3);
  * standard (medium): y = 6x + 18 against four equations in standard form;
  * roman (hard): two candidate equations, I and II, judged separately.
`all_solutions_y` (hard) is the repeated-line question with the parameter on y:
every point of 2x + 3y = 7 written as (−3r/2 + 7/2, r).
`no_solution_scattered` (hard) is the scattered-terms no-solution question with
four printed choices.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ..kit import MINUS, choices, coef, displayed, num, pick, q, sent, side, solved, std

__all__ = ["partner_equation", "all_solutions_y", "no_solution_scattered"]

SETS = {"many": "infinitely many solutions", "none": "no solution",
        "some": "at least one solution", "one": "exactly one solution"}


def _p(v) -> list:
    v = q(v)
    return [v.numerator, v.denominator]


def _rhs(m, b) -> str:
    """'6x + 3', '−6x − 3', '6x'."""
    terms = [coef(m, "x")] + ([num(b)] if q(b) != 0 else [])
    out = terms[0]
    for t in terms[1:]:
        out += f" {MINUS} {t[1:]}" if t.startswith(MINUS) else f" + {t}"
    return out


def _add_const(head: str, b) -> str:
    b = q(b)
    if b == 0:
        return head
    return f"{head} {MINUS} {num(-b)}" if b < 0 else f"{head} + {num(b)}"


# ------------------------------------------------ which equation could be second

def partner_equation(rng: random.Random, seed: int, *, shape=None, outcome=None,
                     m=None, b=None, f=None, d=None, a=None, bb=None, c=None,
                     statements=None, phrasing=None, wrongs=None) -> Item:
    """One equation printed; which other one gives the stated solution set?"""
    shape = shape or rng.choice(["scaled", "standard", "roman"])
    if shape == "roman":
        return _roman(rng, seed, a=a, bb=bb, c=c, outcome=outcome,
                      statements=statements)
    outcome = outcome or rng.choice(["many", "none"])
    m = Q(int(m) if m is not None else rng.choice([i for i in range(-9, 10)
                                                   if i not in (0, 1, -1)]))
    b = Q(int(b) if b is not None else rng.choice([i for i in range(-20, 21) if i]))
    given = solved(1, "y", m, "x", b)
    phrasing = phrasing or rng.choice(["of_two", "in_this"])
    lead = ("One of the equations in a system of two linear equations is given."
            if phrasing == "of_two" else
            "One of the two equations in a system of linear equations is given.")
    tail = ("Which equation could be the second equation in the system?"
            if phrasing == "of_two" else
            "Which equation could be the second equation in this system?")
    stem = displayed(given, sent(f"{lead} The system has {SETS[outcome]}. {tail}"))
    if shape == "scaled":
        f = Q(int(f) if f is not None else rng.choice([2, 3, 4, 5]))
        mx = coef(m, "x")
        opts = {
            "x_only": f"y = {_add_const(f'{num(f)}({mx})', b)}",
            "right_only": f"y = {num(f)}({_rhs(m, b)})",
            "no_const": f"{num(f)}(y) = {_add_const(f'{num(f)}({mx})', b)}",
            "every_term": f"{num(f)}(y) = {num(f)}({_rhs(m, b)})",
        }
        key_name = "every_term" if outcome == "many" else "no_const"
        why = {
            "x_only": Mis(f"multiplied only the x-term by {num(f)}, which changes the "
                          "slope, so the lines cross once", opts["x_only"]),
            "right_only": Mis(f"multiplied the right side by {num(f)} but not y, which "
                              "changes the slope, so the lines cross once",
                              opts["right_only"]),
            "no_const": Mis(f"multiplied both sides by {num(f)} but not the constant, "
                            "which gives a parallel line and no solution",
                            opts["no_const"]),
            "every_term": Mis(f"multiplied every term by {num(f)}, which gives the same "
                              "line again, so every point on it is a solution",
                              opts["every_term"]),
        }
        rationale = sent(
            f"Multiplying both sides of {given} by {num(f)} gives {opts['every_term']}, "
            "the same line, so that system has infinitely many solutions."
            if outcome == "many" else
            f"{opts['no_const']} simplifies to a line with the same slope, {num(m)}, "
            f"and a different y-intercept, {num(b / f)}, so the two lines are parallel "
            "and the system has no solution.")
        P = {"kind": "sys_partner", "shape": shape, "outcome": outcome, "m": _p(m),
             "b": _p(b), "f": _p(f), "d": _p(0)}
        # spotting the same line is one look; spotting the parallel one means
        # simplifying the option and comparing intercepts too
        difficulty = "easy" if outcome == "many" else "medium"
    else:
        if shape != "standard":
            raise ItemError(f"unknown shape {shape!r}")
        d = Q(int(d) if d is not None else b + rng.choice([-9, -7, -5, -4, 4, 5, 7, 9]))
        if d == b or d == 2 * b:
            raise ItemError("the parallel option would repeat another")
        opts = {
            "same": f"{side(-m, 1)} = {num(b)}",
            "parallel": f"{side(-m, 1)} = {num(d)}",
            "double_all": f"{side(-2 * m, 1)} = {num(2 * b)}",
            "double_slope": f"{side(-2 * m, 1)} = {num(b)}",
        }
        key_name = "same" if outcome == "many" else "parallel"
        why = {
            "same": Mis(f"chose {given} with its x-term moved across, which is the "
                        "same line, so the system would have infinitely many "
                        "solutions", opts["same"]),
            "parallel": Mis("chose an equation with the same slope and a different "
                            "constant, which is a parallel line, so the system would "
                            "have no solution", opts["parallel"]),
            "double_all": Mis("doubled the x-term and the constant but not y, which "
                              "changes the slope, so the lines cross once",
                              opts["double_all"]),
            "double_slope": Mis("doubled the x-term, which changes the slope, so the "
                                "lines cross once", opts["double_slope"]),
        }
        rationale = sent(f"Moving the x-term across writes {given} as {opts['same']}. "
                         + ("That is the same line, so the system has infinitely many "
                            "solutions." if outcome == "many" else
                            f"Keeping {side(-m, 1)} and changing the constant to "
                            f"{num(d)} gives a parallel line, so the system has no "
                            "solution."))
        P = {"kind": "sys_partner", "shape": shape, "outcome": outcome, "m": _p(m),
             "b": _p(b), "f": _p(1), "d": _p(d)}
        difficulty = "medium"
    key = opts[key_name]
    pool = {k: v for k, v in why.items() if k != key_name}
    if wrongs is None:
        wrongs = list(pool)
    ch, reasons, letter = assemble_text(key, pick(pool, wrongs), rng)
    return Item("sys.partner_equation", "choosing the second equation", difficulty,
                seed, stem, "mcq", E(1), letter, rationale, ch, reasons, ch, params=P)


ROMAN_OPTIONS = ["I only", "II only", "I and II", "Neither I nor II"]
SCALES = [Q(3, 2), Q(5, 2), Q(1, 2), Q(3), Q(-2), Q(2)]


def _roman(rng, seed, *, a, bb, c, outcome, statements) -> Item:
    a = Q(int(a) if a is not None else rng.randint(2, 9))
    bb = Q(int(bb) if bb is not None else rng.choice([i for i in range(-9, 10)
                                                      if i not in (0,)]))
    c = Q(int(c) if c is not None else rng.choice([i for i in range(-15, 16) if i]))
    if a == bb or a == -bb:
        raise ItemError("equal coefficients make the sign-flipped line too easy to spot")
    outcome = outcome or rng.choice(["some", "some", "none", "many", "one"])
    if statements is None:
        kinds = ["same", "parallel", "flip_y", "swap"]
        s1, s2 = rng.choice(kinds), rng.choice(kinds)
        t1, t2 = rng.choice(SCALES), rng.choice(SCALES)
        e1, e2 = (rng.choice([-6, -4, 4, 6, 9]) for _ in range(2))
        statements = [(s1, t1, e1), (s2, t2, e2)]
    rows, descs = [], []
    for kind, t, e in statements:
        t, e = q(t), q(e)
        if kind == "same":
            r = (t * a, t * bb, t * c)
            desc = "is the given equation multiplied by a constant, the same line"
        elif kind == "parallel":
            r = (t * a, t * bb, t * c + e)
            desc = "has the same slope as the given line and a different intercept, " \
                   "a parallel line"
        elif kind == "flip_y":
            r = (t * a, -t * bb, t * c)
            desc = "has a different slope from the given line, so it crosses it once"
        elif kind == "swap":
            r = (t * bb, t * a, t * c)
            desc = "has a different slope from the given line, so it crosses it once"
        else:
            raise ItemError(f"unknown statement {kind!r}")
        rows.append(r)
        descs.append(desc)
    if rows[0] == rows[1]:
        raise ItemError("I and II would be the same equation")
    truth = []
    for A, B, C in rows:
        det = a * B - A * bb
        if det != 0:
            kind_set = "one"
        elif a * C - A * c == 0:
            kind_set = "many"
        else:
            kind_set = "none"
        truth.append({"some": kind_set in ("one", "many"), "none": kind_set == "none",
                      "many": kind_set == "many", "one": kind_set == "one"}[outcome])
    key = {(True, False): "I only", (False, True): "II only", (True, True): "I and II",
           (False, False): "Neither I nor II"}[tuple(truth)]
    eqs = [std(A, B, C, style="dec") for A, B, C in rows]
    given = std(a, bb, c)
    stem = displayed(given,
                     sent("The given equation is one equation in a system of two linear "
                          f"equations. If the system of equations has {SETS[outcome]}, "
                          "which of the following equations could be the other equation "
                          "in the system?"),
                     f"I. {eqs[0]}", f"II. {eqs[1]}")
    claims = {"I only": (True, False), "II only": (False, True),
              "I and II": (True, True), "Neither I nor II": (False, False)}
    why = []
    for o in ROMAN_OPTIONS:
        if o == key:
            why.append("")
            continue
        wrong = [i for i in (0, 1) if claims[o][i] != truth[i]]
        why.append("; ".join(
            f"judged {'I' if i == 0 else 'II'} wrongly: it {descs[i]}" for i in wrong))
    P = {"kind": "sys_partner", "shape": "roman", "outcome": outcome, "a": _p(a),
         "bb": _p(bb), "c": _p(c),
         "rows": [[_p(A), _p(B), _p(C)] for A, B, C in rows]}
    rationale = sent(f"Equation I {descs[0]}, and equation II {descs[1]}. A system has "
                     f"{SETS[outcome]} exactly when "
                     + {"some": "the two lines are not two different parallel lines",
                        "none": "the two lines are parallel and different",
                        "many": "the two equations are the same line",
                        "one": "the two lines have different slopes"}[outcome]
                     + f", so the answer is {key}.")
    return Item("sys.partner_equation", "choosing the second equation", "hard", seed,
                stem, "mcq", E(1), "ABCD"[ROMAN_OPTIONS.index(key)], rationale,
                list(ROMAN_OPTIONS), why, list(ROMAN_OPTIONS), params=P)


# -------------------------------- every point of a repeated line, by y = r

def _ratio(n, d, var: str) -> str:
    """One printed fraction: −3r/2, r/5, 2r/3, −r."""
    f = q(n) / q(d)
    sign = MINUS if f < 0 else ""
    top = abs(f.numerator)
    head = var if top == 1 else f"{top}{var}"
    return f"{sign}{head}" if f.denominator == 1 else f"{sign}{head}/{f.denominator}"


def _affine(slope, const, var: str) -> str:
    out = _ratio(slope, 1, var)
    const = q(const)
    if const == 0:
        return out
    return f"{out} {MINUS} {num(-const)}" if const < 0 else f"{out} + {num(const)}"


def all_solutions_y(rng: random.Random, seed: int, *, a=None, b=None, c=None, k=None,
                    var="r", wrongs=None) -> Item:
    """a·x + b·y = c printed twice over; every common point, with y = r."""
    a = Q(int(a) if a is not None else rng.randint(2, 9))
    b = Q(int(b) if b is not None else rng.randint(2, 12))
    c = Q(int(c) if c is not None else rng.randint(2, 30))
    k = Q(int(k) if k is not None else rng.choice([2, 3, 4, 5]))
    if a == b or b % a == 0 or c % a == 0 or a % b == 0:
        raise ItemError("the printed fractions would collapse into whole numbers")
    eq1, eq2 = std(a, b, c), std(k * a, k * b, k * c)
    stem = displayed(eq1, eq2,
                     sent(f"For each real number {var}, which of the following points "
                          f"lies on the graph of each equation in the xy-plane for "
                          f"the given system?"))
    xr = _affine(-b / a, c / a, var)
    key = f"({xr}, {var})"
    pool = {
        "by_factor": Mis("divided by the factor relating the two equations instead of "
                         "solving either one",
                         f"({_affine(Q(1) / k, c, var)}, {_affine(-Q(1) / k, k * c, var)})"),
        "sign_y": Mis("solved for y but lost the sign of the x-term",
                      f"({var}, {_affine(a / b, c / b, var)})"),
        "swapped": Mis("solved for x and then wrote that expression as y",
                       f"({var}, {xr})"),
        "no_divide": Mis("never divided by the coefficient of x",
                         f"({_affine(-b, c, var)}, {var})"),
        "raw_const": Mis("divided the y-term by the coefficient of x but not the "
                         "constant", f"({_affine(-b / a, c, var)}, {var})"),
    }
    P = {"kind": "sys_all_points_y", "a": _p(a), "b": _p(b), "c": _p(c), "k": _p(k),
         "var": var}
    rationale = sent(f"The second equation is {num(k)} times the first, so the two "
                     f"describe one line. Putting y = {var} into {eq1} and solving for "
                     f"x gives x = {xr}.")
    if wrongs is None:
        wrongs = list(pool)
        rng.shuffle(wrongs)
    ch, why, letter = assemble_text(key, pick(pool, wrongs), rng)
    return Item("sys.all_solutions_y", "every point of a repeated line, by y", "hard",
                seed, stem, "mcq", E(1), letter, rationale, ch, why, ch, params=P)


# ----------------------------- scattered terms, a constant, four printed choices

def no_solution_scattered(rng: random.Random, seed: int, *, alpha=None, beta=None,
                          delta=None, phi=None, eta=None, split=None, letter=None,
                          wrongs=None) -> Item:
    """α·x + s·y = (s − β)·y + δ and L·y = η − φ·x: no solution when L = β·φ/α."""
    letter = letter or rng.choice(["a", "b", "c", "h", "k", "p", "r", "t", "w"])
    alpha = Q(int(alpha) if alpha is not None else rng.choice([2, 3, 4, 5, 6, 8, 12]))
    beta = Q(int(beta) if beta is not None else rng.choice([i for i in range(-24, 25)
                                                            if i]))
    phi = Q(int(phi) if phi is not None else rng.choice([i for i in range(-12, 13)
                                                         if i]))
    delta = Q(int(delta) if delta is not None else rng.choice([i for i in range(-15, 16)
                                                               if i]))
    eta = q(eta) if eta is not None else Q(rng.choice([i for i in range(-15, 16) if i]))
    split = Q(int(split) if split is not None else rng.choice([i for i in range(-12, 13)
                                                               if i]))
    C = split - beta
    if C == 0:
        raise ItemError("the y-terms must appear on both sides")
    key = beta * phi / alpha
    if key == 0 or key.denominator != 1:
        raise ItemError("the constant should come out a whole number")
    if eta * alpha == delta * phi:
        raise ItemError("with these numbers the system has infinitely many solutions")
    F = -phi
    eq1 = f"{side(alpha, split)} = {_add_const(coef(C, 'y'), delta)}"
    eq2 = f"{letter}y = {num(eta)}" + (f" {MINUS} {coef(-F, 'x')}" if F < 0
                                       else f" + {coef(F, 'x')}")
    stem = displayed(eq1, eq2,
                     sent(f"In the given system of equations, {letter} is a constant. "
                          f"If the system has no solution, what is the value of "
                          f"{letter}?"))
    pool = {
        "sign": Mis("reversed the sign while gathering the y-terms", -key),
        "left_coef": Mis("read the y-coefficient on the left of the first equation "
                         "without gathering", split),
        "missing_y": Mis("matched the coefficients before gathering the y-terms of the "
                         "first equation", split * phi / alpha),
        "zero": Mis(f"took {letter} = 0, as if removing the y-term would empty the "
                    "system", 0),
        "no_scale": Mis("gathered the y-terms but did not scale to match the "
                        "coefficients of x", beta),
        "right_coef": Mis("read the y-coefficient on the right of the first equation",
                          C),
    }
    P = {"kind": "sys_no_solution_scattered", "shape": "x_first", "alpha": _p(alpha),
         "beta": _p(beta), "delta": _p(delta), "phi": _p(phi), "eta": _p(eta)}
    keyx = E(key)
    rationale = sent(f"Collecting the y-terms turns the first equation into "
                     f"{std(alpha, beta, delta)}, and the second is "
                     f"{coef(phi, 'x')} + {letter}y = {num(eta)}. "
                     f"Two lines are parallel when their coefficients are in the same "
                     f"ratio, which needs {letter} = {num(key)}.")
    if wrongs is None:
        wrongs = list(pool)
        rng.shuffle(wrongs)
    ch, tex, why, ltr = choices(keyx, pick(pool, wrongs), rng)
    return Item("sys.no_solution_scattered", "no solution after gathering", "hard",
                seed, stem, "mcq", keyx, ltr, rationale, ch, why, tex, params=P)
