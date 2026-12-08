"""Wave m1 easy templates, modelled on the topic's official easy items.

One step, friendly numbers and a direct question: evaluate a model at a
stated input, read a starting value or a y-intercept, say what an intercept
means, or write the doubling equation a situation describes. Each is a
sibling of the original that tests the same skill (`<original>_easy<k>`), but
none of them calls or changes anything an original template uses.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....item import ItemError, Mis
from ..common import (MINUS, dec, num, pair, pick, point, poly_text, q, sig, text_item,
                      value_item)
from ..figures import context_curve

__all__ = ["exp_model_easy1", "exp_evaluate_easy1", "evaluate_easy1", "evaluate_easy2",
           "quad_feature_easy1", "quad_feature_easy2", "y_intercept_easy1",
           "exp_steps_easy1"]


def _ctx(pool: list, rng: random.Random, ctx):
    return pool[rng.randrange(len(pool))] if ctx is None else pool[ctx]


def _three(key, mistakes, signed: bool = False):
    """Refuse a draw unless three distinct named wrong answers can print.

    `assemble` would otherwise patch a short pool with an unexplained near-miss.
    """
    k = q(key)
    vals = {q(m.value) for m in mistakes if m.value is not None}
    vals.discard(k)
    if not signed:
        vals = {v for v in vals if v > 0}
    if len(vals) < 3:
        raise ItemError("fewer than three named wrong answers")
    return mistakes


def _plain(v) -> str:
    """A numeric option: a whole number with commas, otherwise a short decimal."""
    v = q(v)
    return num(v) if v.denominator == 1 else dec(v)


def _factor_text(f) -> str:
    f = q(f)
    return num(f) if f.denominator == 1 else dec(f)


# ======================================= exp_model: the doubling equation

MODEL_CTX = [
    dict(stem="A scientist places {a} bacteria in a dish. The number of bacteria in "
              "the dish doubles every hour. Which equation gives the number of "
              "bacteria, n, in the dish h hours after the scientist places them in "
              "the dish?",
         lhs="n = ", var="h", f=2, a=(5, 90, 10)),
    dict(stem="On the day a new website went live, it had {a} visitors. On each of the "
              "next several days, the number of visitors was 3 times the number of "
              "visitors the day before. Which equation gives the number of visitors, "
              "v, the website had d days after it went live?",
         lhs="v = ", var="d", f=3, a=(20, 400, 1)),
    dict(stem="A single-elimination chess tournament begins with {a} players. After "
              "each round, half of the players remaining are eliminated. Which "
              "equation gives the number of players, p, remaining after r rounds?",
         lhs="p = ", var="r", f=Q(1, 2), choices=[16, 32, 64, 128, 256]),
    dict(stem="A ball is dropped from a height of {a} feet. Each time the ball "
              "bounces, it rises to half the height from which it fell. Which equation "
              "gives the greatest height h, in feet, that the ball reaches after b "
              "bounces?",
         lhs="h = ", var="b", f=Q(1, 2), choices=[6, 8, 10, 12, 16, 20, 24]),
    dict(stem="At the start of a school day, {a} students at a school had heard a "
              "rumor. Each hour after that, the number of students who had heard the "
              "rumor doubled. Which equation gives the number of students, s, who had "
              "heard the rumor t hours after the start of the school day?",
         lhs="s = ", var="t", f=2, a=(2, 16, 1)),
    dict(stem="In the first year of a tree-planting program, a city planted {a} trees. "
              "Each year after that, the city planted twice as many trees as it "
              "planted the year before. Which equation gives the number of trees, T, "
              "that the city planted x years after the first year of the program?",
         lhs="T = ", var="x", f=2, a=(4, 40, 5)),
    dict(stem="On the first day of a study, algae covered {a} square meters of a pond. "
              "Each week after that, the area covered by algae tripled. Which equation "
              "gives the area A, in square meters, covered by algae w weeks after the "
              "first day of the study?",
         lhs="A = ", var="w", f=3, a=(2, 21, 1)),
    dict(stem="A patient is given {a} milligrams of a medicine. Each hour after that, "
              "the amount of the medicine in the patient's body is half the amount "
              "that was there an hour before. Which equation gives the amount M, in "
              "milligrams, of the medicine in the patient's body h hours after it is "
              "given?",
         lhs="M = ", var="h", f=Q(1, 2), a=(2, 17, 50)),
    dict(stem="The number of bacteria in a liquid medium doubles every day. There are "
              "{a} bacteria in the liquid medium at the start of an observation. Which "
              "of the following represents the number of bacteria, y, in the liquid "
              "medium t days after the start of the observation?",
         lhs="y = ", var="t", f=2, a=(10, 90, 1000), half="1/2"),
]


def exp_model_easy1(rng: random.Random, seed: int, *, ctx=None, a=None,
                    wrongs=None) -> object:
    """Doubling, tripling or halving in words; which equation is the model?"""
    d = _ctx(MODEL_CTX, rng, ctx)
    f = q(d["f"])
    if a is None:
        if "choices" in d:
            a = rng.choice(d["choices"])
        else:
            lo, hi, step = d["a"]
            a = rng.randrange(lo, hi) * step
    a = int(a)
    lhs, x = d["lhs"], d["var"]
    ft = _factor_text(f)
    key = f"{lhs}{num(a)}({ft})^{x}"
    inv = 1 / f
    inv_why = {Q(2): "used one-half where the amount doubles",
               Q(3): "used one-third where the amount triples",
               Q(1, 2): "used 2 where the amount is halved"}[f]
    inv_s = (num(inv) if inv.denominator == 1
             else d.get("half", "0.5") if inv == Q(1, 2) else f"1/{inv.denominator}")
    inv_text = f"{lhs}{num(a)}({inv_s})^{x}"
    pool = {
        "power_start": ("raised the starting amount to the power instead of the factor",
                        pair(f"{lhs}{num(a)}^{x}", a, 1, "power")),
        "halved": (inv_why, pair(inv_text, a, inv, x)),
        "swap_factor": ("swapped the starting amount and the factor",
                        pair(f"{lhs}{ft}({num(a)})^{x}", f, a, x)),
        "root_plus": ("halved the exponent and added it on instead of using a factor",
                      pair(f"{lhs}{num(a)}^({x}/2) + {x}", a, 1, "root")),
        "swap_inverse": ("swapped the starting amount and the factor, and inverted the "
                         "factor", pair(f"{lhs}({inv_s})({num(a)})^{x}", inv, a, x)),
    }
    order = ["power_start", "halved", "swap_factor", "root_plus"]
    stem = d["stem"].format(a=num(a))
    why = (f"The amount starts at {num(a)} and is multiplied by {ft} for each 1 that "
           f"{x} increases, so {key}.")
    shape = "double" if f == 2 else ("growth" if f > 1 else "decay")
    r = f - 1 if f > 1 else 1 - f
    P = {"kind": "nlf_exp_model_easy1", "a": a, "r": [r.numerator, r.denominator],
         "shape": shape, "var": x, "lhs": lhs}
    return text_item("nlfunc.exp_model_easy1", "an exponential model from a situation",
                     "easy", seed, stem, key, sig(a, f, x),
                     pick(pool, order, wrongs), rng, P, why)


# ================================ exp_evaluate: a model at a stated input

EXPV_CTX = [
    dict(stem="The function B(t) = {rule} gives the number of bacteria in a sample t "
              "hours after a scientist began observing the sample. How many bacteria "
              "are in the sample {x0} hours after the scientist began observing it?",
         var="t", base=2, a=(1, 11, 50), x0=[2, 3, 4, 5]),
    dict(stem="The number of people who have downloaded a new app is modeled by "
              "D(w) = {rule}, where w is the number of weeks since the app was "
              "released. According to the model, how many people had downloaded the "
              "app {x0} weeks after it was released?",
         var="w", base=3, a=(1, 10, 100), x0=[2, 3, 4]),
    dict(stem="A sample of a radioactive substance has a mass of {a} grams. The "
              "function M(n) = {rule} gives the mass, in grams, of the substance that "
              "remains after n half-lives. What mass of the substance, in grams, "
              "remains after {x0} half-lives?",
         var="n", base=Q(1, 2), a=(5, 51, 16), x0=[3, 4]),
    dict(stem="The function V(t) = {rule} gives the value, in dollars, of an "
              "investment t years after it was made. What is the value of the "
              "investment, in dollars, {x0} years after it was made?",
         var="t", base=Q(11, 10), choices=[1000, 2000, 3000, 4000, 5000, 10000],
         x0=[2, 3]),
    dict(stem="When a rubber ball is dropped, the greatest height, in centimeters, that "
              "it reaches after n bounces is given by h(n) = {rule}. What is the "
              "greatest height, in centimeters, that the ball reaches after {x0} "
              "bounces?",
         var="n", base=Q(1, 2), a=(6, 21, 16), x0=[3, 4]),
    dict(stem="An online video channel had {a} followers when it began posting videos. "
              "The function F(m) = {rule} models the number of followers m months "
              "after the channel began posting videos. According to the model, how "
              "many followers did the channel have {x0} months after it began "
              "posting videos?",
         var="m", base=2, a=(2, 41, 25), x0=[2, 3, 4, 5]),
]


def exp_evaluate_easy1(rng: random.Random, seed: int, *, ctx=None, a=None, x0=None,
                       wrongs=None) -> object:
    """An exponential model in a situation, evaluated at one stated input."""
    d = _ctx(EXPV_CTX, rng, ctx)
    base = q(d["base"])
    if a is None:
        if "choices" in d:
            a = rng.choice(d["choices"])
        else:
            lo, hi, step = d["a"]
            a = rng.randrange(lo, hi) * step
    a = q(a)
    x0 = q(x0 if x0 is not None else rng.choice(d["x0"]))
    key = a * base ** int(x0)
    if key.denominator != 1:
        raise ItemError("the model's value must be a whole number")
    rule = f"{num(a)}({_factor_text(base)})^{d['var']}"
    pool = {
        "no_coefficient": ("gave the power alone, leaving the coefficient out",
                           base ** int(x0)),
        "linear": ("multiplied the base by the exponent instead of raising the base "
                   "to that power", a * base * x0),
        "product_power": ("raised the coefficient to the power as well as the base",
                          (a * base) ** int(x0)),
        "times_base": ("multiplied by the base once regardless of the exponent",
                       a * base),
        "simple": ("added the same percent of the starting amount each year instead "
                   "of compounding", None if base <= 1 or base.denominator == 1
                   else a * (1 + (base - 1) * x0)),
        "one_short": ("raised the base to one less than the input",
                      a * base ** (int(x0) - 1)),
        "plus": ("added the power to the coefficient instead of multiplying",
                 a + base ** int(x0)),
    }
    order = ["no_coefficient", "linear", "times_base", "simple", "one_short", "plus",
             "product_power"]
    mistakes = _three(key, pick(pool, order, wrongs))
    stem = d["stem"].format(rule=rule, a=num(a), x0=num(x0))
    why = (f"{_factor_text(base)} raised to the power {num(x0)} is "
           f"{_plain(base ** int(x0))}, so the model gives {num(a)} · "
           f"{_plain(base ** int(x0))} = {num(key)}.")
    P = {"kind": "nlf_exp_evaluate_easy1", "a": [a.numerator, a.denominator],
         "base": [base.numerator, base.denominator],
         "x0": [x0.numerator, x0.denominator]}
    return value_item("nlfunc.exp_evaluate_easy1", "evaluating an exponential model",
                      "easy", seed, stem, key, mistakes, rng, P, why,
                      fmt_value=_plain, signed=False)


# ================================== evaluate: a nonlinear model, one input

def evaluate_easy1(rng: random.Random, seed: int, *, form=None, wrongs=None,
                   **kw) -> object:
    """A quadratic, cubic or square-root model in a situation, at one input."""
    form = form or rng.choice(["fall", "cube", "drop_time", "revenue", "shot", "cost"])

    if form == "fall":
        t = int(kw.get("t", rng.randint(3, 6)))
        key = q(16 * t * t)
        stem = ("The distance d, in feet, that an object falls t seconds after it is "
                "dropped is given by d(t) = 16t². How many feet does the object fall "
                f"in the first {t} seconds after it is dropped?")
        pool = {
            "doubled": ("multiplied by 2 instead of squaring", q(16 * 2 * t)),
            "square_product": ("squared the coefficient along with t",
                               q((16 * t) ** 2)),
            "no_square": ("left out the square", q(16 * t)),
        }
        order = ["doubled", "square_product", "no_square"]
        why = f"d({t}) = 16({t})² = 16 · {t * t} = {num(key)}."
        P = {"t": t}

    elif form == "cube":
        s = int(kw.get("s", rng.randint(4, 12)))
        key = q(s ** 3)
        stem = ("A company makes storage boxes in the shape of a cube. The function "
                "V(s) = s³ gives the volume, in cubic inches, of a box with edges that "
                "are s inches long. What is the volume, in cubic inches, of a box with "
                f"edges that are {s} inches long?")
        pool = {
            "times_three": ("multiplied by 3 instead of cubing", q(3 * s)),
            "square": ("squared the edge length instead of cubing it", q(s * s)),
            "surface": ("found the surface area instead of the volume", q(6 * s * s)),
            "plus_three": ("added 3 instead of cubing", q(s + 3)),
        }
        order = ["times_three", "square", "surface", "plus_three"]
        why = f"V({s}) = {s}³ = {num(key)}."
        P = {"s": s}

    elif form == "drop_time":
        k = int(kw.get("k", rng.randint(2, 6)))
        h = 16 * k * k
        key = q(k)
        stem = ("The time t, in seconds, that it takes an object dropped from a height "
                "of h feet to reach the ground is given by t(h) = √h/4. How many "
                "seconds does it take an object dropped from a height of "
                f"{num(h)} feet to reach the ground?")
        pool = {
            "no_divide": ("took the square root but did not divide by 4", q(4 * k)),
            "no_root": ("divided by 4 without taking the square root", q(4 * k * k)),
            "root_after": ("divided by 4 before taking the square root", q(2 * k)),
        }
        order = ["no_divide", "no_root", "root_after"]
        why = f"√{num(h)} = {4 * k}, and {4 * k}/4 = {k}."
        P = {"h": h}

    elif form == "revenue":
        n0 = int(kw.get("n0", rng.choice([300, 400, 500, 600])))
        m = int(kw.get("m", rng.choice([5, 10])))
        p = int(kw.get("p", rng.randint(10, 25)))
        sold = n0 - m * p
        if sold <= 0:
            raise ItemError("the theater must still sell tickets at that price")
        key = q(p * sold)
        stem = (f"A theater predicts that if it charges p dollars for a ticket, it "
                f"will sell {n0} {MINUS} {m}p tickets. The function "
                f"R(p) = p({n0} {MINUS} {m}p) gives the theater's predicted revenue, "
                f"in dollars, from ticket sales. What is the predicted revenue, in "
                f"dollars, if the theater charges ${p} for a ticket?")
        pool = {
            "tickets": ("gave the number of tickets sold rather than the revenue",
                        q(sold)),
            "no_sub": ("left the subtraction out of the second factor", q(n0 * p)),
            "sub_once": ("subtracted the coefficient once instead of multiplying it "
                         "by the price", q(p * (n0 - m))),
        }
        order = ["tickets", "no_sub", "sub_once"]
        why = (f"At p = {p} the theater sells {n0} {MINUS} {m * p} = {sold} tickets, "
               f"so R({p}) = {p} · {sold} = {num(key)}.")
        P = {"n0": n0, "m": m, "p": p}

    elif form == "shot":
        b = int(kw.get("b", rng.randint(24, 40)))
        c = int(kw.get("c", rng.randint(5, 8)))
        t = int(kw.get("t", rng.choice([1, 2])))
        key = q(-16 * t * t + b * t + c)
        if key <= 0:
            raise ItemError("the ball must still be in the air")
        stem = ("The height h, in feet, of a basketball t seconds after it is shot is "
                f"modeled by h(t) = {MINUS}16t² + {b}t + {c}. What is the height of "
                f"the basketball, in feet, {t} {'second' if t == 1 else 'seconds'} "
                "after it is shot?")
        pool = {
            "sign": ("added the squared term instead of subtracting it",
                     q(16 * t * t + b * t + c)),
            "drop_square": ("left the squared term out", q(b * t + c)),
            "no_coef": ("subtracted t² without multiplying it by 16",
                        q(-t * t + b * t + c)),
            "doubled": ("multiplied t by 2 instead of squaring it",
                        q(-16 * 2 * t + b * t + c)),
        }
        order = ["sign", "drop_square", "no_coef", "doubled"]
        why = (f"h({t}) = {MINUS}16({t})² + {b}({t}) + {c} = {num(key)}.")
        P = {"b": b, "c": c, "t": t}

    else:                                                           # cost
        x = int(kw.get("x", rng.randrange(1, 7) * 10))
        k = int(kw.get("k", rng.randrange(5, 21) * 20))
        key = Q(x * x, 2) + k
        stem = ("A small company's daily cost, in dollars, of making x units of a "
                f"product is given by C(x) = 0.5x² + {k}. What is the company's daily "
                f"cost, in dollars, of making {x} units?")
        pool = {
            "doubled": ("multiplied by 2 instead of squaring", Q(2 * x, 2) + k),
            "square_coef": ("squared 0.5 along with x", Q(x * x, 4) + k),
            "no_constant": ("left the constant term out", Q(x * x, 2)),
            "no_half": ("forgot to multiply by 0.5", q(x * x + k)),
        }
        order = ["doubled", "square_coef", "no_constant", "no_half"]
        why = f"C({x}) = 0.5({x})² + {k} = {num(Q(x * x, 2))} + {k} = {num(key)}."
        P = {"x": x, "k": k}

    mistakes = _three(key, [Mis(*pool[n]) for n in (order if wrongs is None else wrongs)])
    P = {"kind": "nlf_evaluate_easy1", "form": form, **P}
    return value_item("nlfunc.evaluate_easy1", "evaluating a model at one input", "easy",
                      seed, stem, key, mistakes, rng, P, why, fmt_value=_plain,
                      signed=False)


# ==================================== evaluate: a point on the graph

POINT_FRAMES = [
    "{rule} For the function {n} defined above, which of the following points lies on "
    "the graph of y = {n}(x) in the xy-plane?",
    "The function {n} is defined by {rule}. Which of the following points is on the "
    "graph of y = {n}(x) in the xy-plane?",
    "Which of the following points lies on the graph of y = {body} in the xy-plane?",
]


def evaluate_easy2(rng: random.Random, seed: int, *, n_=None, lead=None, k=None,
                   x0=None, name=None, frame=None, wrongs=None) -> object:
    """y = a·xⁿ + k: which printed point is on the graph?"""
    n_ = int(n_ if n_ is not None else rng.choice([2, 2, 3]))
    lead = int(lead if lead is not None else rng.choice([1, 1, 2]))
    k = int(k if k is not None else rng.choice([-1, 1]) * rng.randint(2, 12))
    x0 = int(x0 if x0 is not None else rng.choice([-3, -2, 2, 3, 4]))
    name = name or rng.choice(["f", "g", "h"])
    frame = rng.randrange(len(POINT_FRAMES)) if frame is None else frame

    def f(x):
        return lead * x ** n_ + k

    y0 = f(x0)
    body = poly_text([k] + [0] * (n_ - 1) + [lead])
    pool = {
        "neg_power": ("squared the negative input as if the minus sign stayed outside"
                      if n_ % 2 == 0 else "dropped the sign of the input when cubing",
                      None if x0 > 0 else
                      (x0, (-lead * x0 ** n_ if n_ % 2 == 0 else lead * abs(x0) ** n_)
                       + k)),
        "doubled": ("multiplied the input by the exponent instead of raising it",
                    (x0, lead * n_ * x0 + k)),
        "sign_const": ("used the opposite sign for the constant term",
                       (x0, lead * x0 ** n_ - k)),
        "swapped": ("swapped the two coordinates", (y0, x0)),
        "no_power": ("left the input unraised", (x0, lead * x0 + k)),
    }
    order = ["neg_power", "doubled", "sign_const", "swapped", "no_power"]
    entries = {}
    for nm, (why_, pt) in pool.items():
        # a misread that happens to land on the curve would be a second answer
        if pt is None or f(pt[0]) == pt[1]:
            entries[nm] = (why_, None)
        else:
            entries[nm] = (why_, pair(point(*pt), *pt))
    key = point(x0, y0)
    rule = f"{name}(x) = {body}"
    stem = POINT_FRAMES[frame].format(rule=rule, n=name, body=body)
    lhs = f"{name}({num(x0)})" if f"{name}(x)" in stem else "y"
    why = f"At x = {num(x0)}, {lhs} = {num(y0)}, so {key} is on the graph."
    P = {"kind": "nlf_evaluate_easy2", "n": n_, "lead": lead, "k": k, "x0": x0}
    return text_item("nlfunc.evaluate_easy2", "a point on the graph of a function",
                     "easy", seed, stem, key, sig(x0, y0),
                     pick(entries, order, wrongs), rng, P, why)


# ============================ quad_feature: the y-intercept, said in words

HOURS = [5, 6, 7, 8, 9, 10]
MONTHS = ["May", "June", "July", "August", "December", "January", "February"]

FEATURE_CTX = [
    dict(stem="y = {rule} The given equation models the temperature y, in degrees "
              "Fahrenheit, in a city x hours after {when}, where 0 ≤ x ≤ {span}. "
              "Which statement is the best interpretation of the y-intercept of the "
              "graph of this equation in the xy-plane?",
         say="{at}, the temperature in the city was {v}°F.", clock=[5, 6, 7],
         a=[2, 4], b=(2, 7), c=(40, 71), span=[8, 10]),
    dict(stem="The number of visitors y in a museum x hours after it opens at {when} "
              "is modeled by the equation y = {rule}, where 0 ≤ x ≤ {span}. Which of "
              "the following is the best interpretation of the y-intercept of the "
              "graph of this equation in the xy-plane?",
         say="{at}, the estimated number of visitors in the museum was {v}.",
         clock=[9, 10], a=[-2, -3, -4], b=(20, 41), c=(10, 61), span=[8]),
    dict(stem="y = {rule} The given equation models the depth y, in feet, of the water "
              "in a reservoir x days after {when}, where 0 ≤ x ≤ {span}. Which "
              "statement is the best interpretation of the y-intercept of the graph "
              "of this equation in the xy-plane?",
         say="{at}, the depth of the water in the reservoir was {v} feet.",
         months=["May", "June", "July", "August"], a=[10, 20], b=(1, 4), c=(30, 91),
         span=[20, 30]),
    dict(stem="A store manager models the number of customers y in the store x hours "
              "after {when} with the equation y = {rule}, where 0 ≤ x ≤ {span}. Which "
              "statement is the best interpretation of the y-intercept of the graph "
              "of this equation in the xy-plane?",
         say="{at}, the estimated number of customers in the store was {v}.",
         clock=[8, 9, 10], a=[-1, -2, -3], b=(10, 31), c=(5, 41), span=[10]),
    dict(stem="y = {rule} The equation models the number of people y waiting in line "
              "for a ride at an amusement park x hours after {when}, where "
              "0 ≤ x ≤ {span}. Which statement is the best interpretation of the "
              "y-intercept of the graph of this equation in the xy-plane?",
         say="{at}, the estimated number of people waiting in line was {v}.",
         clock=[9, 10], a=[-2, -3, -4], b=(20, 41), c=(15, 61), span=[10]),
    dict(stem="The depth y, in inches, of the snow at a ski resort x days after {when} "
              "is modeled by y = {rule}, where 0 ≤ x ≤ {span}. Which statement is the "
              "best interpretation of the y-intercept of the graph of this equation "
              "in the xy-plane?",
         say="{at}, the depth of the snow at the resort was {v} inches.",
         months=["December", "January", "February"], a=[10, 20], b=(1, 4), c=(12, 49),
         span=[30]),
]


def _rule(a, b, c) -> str:
    """−4x² + 40x + 25, or −(1/10)x² + 2x + 45 when a names a denominator."""
    head = f"{MINUS}{-a}x²" if a < 0 else f"{MINUS}(1/{a})x²"
    if a == -1:
        head = f"{MINUS}x²"
    return f"{head} + {b}x + {c}"


def quad_feature_easy1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None,
                       c=None, start=None, span=None, wrongs=None) -> object:
    """What the y-intercept of a quadratic model means, from its equation."""
    d = _ctx(FEATURE_CTX, rng, ctx)
    a = int(a if a is not None else rng.choice(d["a"]))
    b = int(b if b is not None else rng.randrange(*d["b"]))
    c = int(c if c is not None else rng.randrange(*d["c"]))
    span = int(span if span is not None else rng.choice(d["span"]))
    lead = Q(a) if a < 0 else Q(-1, a)

    def y(x):
        return lead * x * x + b * x + c

    if min(y(x) for x in range(span + 1)) < 0:
        raise ItemError("the model must stay at or above zero on its domain")
    if "clock" in d:
        h = int(start if start is not None else rng.choice(d["clock"]))
        when, at, at_next = f"{h}:00 a.m.", f"At {h}:00 a.m.", f"At {h + 1}:00 a.m."
        label = h
    else:
        mo = d["months"][rng.randrange(len(d["months"]))] if start is None \
            else d["months"][start]
        when, at, at_next = f"{mo} 1", f"On {mo} 1", f"On {mo} 2"
        label = mo
    key = d["say"].format(at=at, v=num(c))
    pool = {
        "zero_same": ("read the y-intercept as a zero of the model",
                      pair(d["say"].format(at=at, v="0"), "start", 0)),
        "zero_next": ("shifted the starting time on and read the value as zero",
                      pair(d["say"].format(at=at_next, v="0"), "next", 0)),
        "next": ("shifted the starting time on by one unit",
                 pair(d["say"].format(at=at_next, v=num(c)), "next", c)),
    }
    order = ["zero_same", "zero_next", "next"]
    stem = d["stem"].format(rule=_rule(a, b, c), when=when, span=num(span))
    why = (f"x = 0 is {when}, and at x = 0 the model gives {num(c)}, the constant "
           f"term.")
    P = {"kind": "nlf_quad_feature_easy1", "c": c, "b": b,
         "lead": [lead.numerator, lead.denominator], "start": str(label)}
    return text_item("nlfunc.quad_feature_easy1", "what a y-intercept means in context",
                     "easy", seed, stem, key, sig("start", c),
                     pick(pool, order, wrongs), rng, P, why)


GRAPH_CTX = [
    dict(stem="The graph shows a roller coaster car's height above the ground y, in "
              "meters, x seconds after the car began moving down its first hill. Which "
              "of the following is the best interpretation of the y-intercept of the "
              "graph?",
         key="The car's height was {v} meters above the ground when it began moving "
             "down its first hill.",
         zero="The car's height was 0 meters above the ground {v} seconds after it "
              "began moving down its first hill.",
         low="The car's minimum height was {v} meters above the ground.",
         m=5, xlabel="Time (seconds)", ylabel="Height (meters)", coast=True),
    dict(stem="The graph shows a hawk's height above the ground y, in feet, x seconds "
              "after the hawk began a dive toward a field. What is the best "
              "interpretation of the y-intercept of the graph?",
         key="The hawk's height was {v} feet above the ground when it began its dive.",
         zero="The hawk's height was 0 feet above the ground {v} seconds after it "
              "began its dive.",
         low="The hawk's minimum height was {v} feet above the ground.",
         m=10, xlabel="Time (seconds)", ylabel="Height (feet)"),
    dict(stem="The graph shows the temperature y, in degrees Celsius, inside a "
              "greenhouse x hours after midnight. Which of the following is the best "
              "interpretation of the y-intercept of the graph?",
         key="At midnight, the temperature inside the greenhouse was {v}°C.",
         zero="{v} hours after midnight, the temperature inside the greenhouse was "
              "0°C.",
         low="The minimum temperature inside the greenhouse was {v}°C.",
         m=2, xlabel="Hours after midnight", ylabel="Temperature (°C)"),
    dict(stem="The graph shows a skateboarder's height y, in feet, above the bottom of "
              "a ramp x seconds after she started down the ramp. Which of the "
              "following is the best interpretation of the y-intercept of the graph?",
         key="The skateboarder's height was {v} feet above the bottom of the ramp when "
             "she started down the ramp.",
         zero="The skateboarder's height was 0 feet above the bottom of the ramp {v} "
              "seconds after she started down the ramp.",
         low="The skateboarder's minimum height was {v} feet above the bottom of the "
             "ramp.",
         m=1, xlabel="Time (seconds)", ylabel="Height (feet)", coast=True),
    dict(stem="The graph shows the depth y, in feet, of the water at a harbor x hours "
              "after 12:00 noon. What is the best interpretation of the y-intercept of "
              "the graph?",
         key="At 12:00 noon, the depth of the water at the harbor was {v} feet.",
         zero="{v} hours after 12:00 noon, the depth of the water at the harbor was "
              "0 feet.",
         low="The minimum depth of the water at the harbor was {v} feet.",
         m=2, xlabel="Hours after 12:00 noon", ylabel="Depth (feet)"),
]


def quad_feature_easy2(rng: random.Random, seed: int, *, ctx=None, h=None, k=None,
                       c=None, wrongs=None) -> object:
    """What the y-intercept of a drawn quadratic model means, in new situations."""
    d = _ctx(GRAPH_CTX, rng, ctx)
    m = d["m"]
    h = int(h if h is not None else rng.randint(3, 7))
    k = int(k if k is not None else rng.randint(1, 4))
    start = int(c if c is not None else k + rng.randint(3, 7))
    aa = Q(start - k, h ** 2)
    top = start + 2
    if aa <= 0 or top > 12:
        raise ItemError("the drawn parabola must fit a readable window")
    if d.get("coast") and h < 5:
        # an unpowered car or rider cannot climb back above where it started,
        # so by x = 10 the curve must not pass its starting height
        raise ItemError("a coasting car or rider would end higher than it started")

    def fnc(x, aa=float(aa), h=h, k=k, m=m):
        return m * (aa * (x - h) ** 2 + k)

    fig = context_curve(fnc, 0, 10, 0, top * m, xstep=1, ystep=m, xlabel=d["xlabel"],
                        ylabel=d["ylabel"], dots=[(0, start * m)])
    v = start * m
    key = d["key"].format(v=num(v))
    pool = {
        "zero_at_h": ("read the y-intercept as a value of zero at a later time",
                      pair(d["zero"].format(v=num(v)), "zero", v)),
        "min_zero": ("took the bottom of the vertical axis, 0, as the minimum, though "
                     "the curve never comes down to 0",
                     pair(d["low"].format(v="0"), "min", 0)),
        "min_start": ("called the starting value the minimum",
                      pair(d["low"].format(v=num(v)), "min", v)),
    }
    order = ["zero_at_h", "min_zero", "min_start"]
    why = (f"The graph meets the vertical axis at {num(v)}, and x = 0 is the moment "
           f"the measurements start.")
    P = {"kind": "nlf_quad_feature_easy2", "mode": "graph", "start": v, "h": h, "k": k}
    return text_item("nlfunc.quad_feature_easy2", "what a y-intercept means on a graph",
                     "easy", seed, d["stem"], key, sig("start", v),
                     pick(pool, order, wrongs), rng, P, why, figure=fig)


# ======================================= y_intercept: as a point, from a rule

Y_FRAMES = [
    "What is the y-intercept of the graph of y = {body} in the xy-plane?",
    "The function {n} is defined by {rule}. In the xy-plane, the graph of y = {n}(x) "
    "crosses the y-axis at which point?",
    "In the xy-plane, at which point does the graph of y = {body} intersect the "
    "y-axis?",
]


def y_intercept_easy1(rng: random.Random, seed: int, *, n_=None, lead=None, k=None,
                      name=None, frame=None, wrongs=None) -> object:
    """y = a·xⁿ + k: the point where the graph meets the y-axis."""
    n_ = int(n_ if n_ is not None else rng.choice([2, 2, 3, 4]))
    lead = int(lead if lead is not None else rng.choice([1, 1, 2, 3, 4]))
    k = int(k if k is not None else rng.choice([-1, 1]) * rng.randint(2, 60))
    name = name or rng.choice(["f", "g", "h", "p"])
    frame = rng.randrange(len(Y_FRAMES)) if frame is None else frame
    body = poly_text([k] + [0] * (n_ - 1) + [lead])
    key = point(0, k)
    pool = {
        "lead_coef": ("gave the leading coefficient instead of the constant term",
                      None if lead == 1 else pair(point(0, lead), 0, lead)),
        "swapped": ("wrote the constant as the x-coordinate", pair(point(k, 0), k, 0)),
        "sign": ("changed the sign of the constant term", pair(point(0, -k), 0, -k)),
        "at_one": ("evaluated the function at x = 1 instead of x = 0",
                   pair(point(0, lead + k), 0, lead + k)),
        "origin": ("assumed the graph passes through the origin", pair(point(0, 0), 0, 0)),
    }
    order = ["lead_coef", "swapped", "sign", "at_one", "origin"]
    stem = Y_FRAMES[frame].format(body=body, n=name, rule=f"{name}(x) = {body}")
    why = (f"At x = 0 the term with x is 0, so y = {num(k)} and the graph crosses the "
           f"y-axis at {key}.")
    P = {"kind": "nlf_y_intercept_easy1", "n": n_, "lead": lead, "k": k}
    return text_item("nlfunc.y_intercept_easy1", "the y-intercept of a curve", "easy",
                     seed, stem, key, sig(0, k), pick(pool, order, wrongs), rng, P, why)


# ============================================ exp_steps: repeated doubling

STEPS_CTX = [
    dict(stem="A colony of {a} bacteria doubles in size every hour. How many bacteria "
              "will be in the colony after {n} hours?",
         f=2, a=(2, 51, 10), n=[2, 3, 4, 5]),
    dict(stem="A video was shared {a} times on the day it was posted. On each day "
              "after that, it was shared 3 times as many times as on the day before. "
              "How many times was the video shared on the day that was {n} days after "
              "the day it was posted?",
         f=3, a=(5, 41, 1), n=[2, 3, 4]),
    dict(stem="A ball is dropped from a height of {a} feet. Each time the ball "
              "bounces, it rises to half the height from which it fell. How high, in "
              "feet, does the ball rise after it has bounced {n} times?",
         f=Q(1, 2), choices=[16, 24, 32, 40, 48, 64, 80], n=[2, 3, 4]),
    dict(stem="A single-elimination tennis tournament begins with {a} players. Half of "
              "the remaining players are eliminated in each round. How many players "
              "remain after {n} rounds?",
         f=Q(1, 2), choices=[32, 64, 128], n=[2, 3, 4]),
    dict(stem="Algae cover {a} square meters of a pond. The area covered by the algae "
              "doubles every week. How many square meters of the pond will the algae "
              "cover after {n} weeks?",
         f=2, a=(2, 16, 1), n=[2, 3, 4]),
]


def exp_steps_easy1(rng: random.Random, seed: int, *, ctx=None, a=None, n=None,
                    wrongs=None) -> object:
    """Doubling, tripling or halving a few times over: the value after n steps."""
    d = _ctx(STEPS_CTX, rng, ctx)
    f = q(d["f"])
    if a is None:
        if "choices" in d:
            a = rng.choice(d["choices"])
        else:
            lo, hi, step = d["a"]
            a = rng.randrange(lo, hi) * step
    a = q(a)
    n = int(n if n is not None else rng.choice(d["n"]))
    key = a * f ** n
    if key.denominator != 1:
        raise ItemError("the count must come out whole")
    pool = {
        "one_short": ("counted one step too few", a * f ** (n - 1)),
        "linear": ("added or took away the same amount each step instead of "
                   "multiplying", a + (f - 1) * a * n),
        "times_n": ("multiplied by the factor and then by the number of steps",
                    None if f < 1 else a * f * n),
        "one_step": ("applied the change only once", a * f),
        "one_extra": ("counted one step too many", a * f ** (n + 1)),
        "inverse": ("doubled where the amount is halved", None if f > 1 else a / f ** n),
    }
    order = ["one_short", "linear", "times_n", "one_step", "one_extra", "inverse"]
    mistakes = _three(key, [m for m in pick(pool, order, wrongs)
                            if q(m.value).denominator == 1])
    stem = d["stem"].format(a=num(a), n=num(n))
    why = (f"Each step multiplies by {_factor_text(f)}, so after {n} steps the amount "
           f"is {num(a)}({_factor_text(f)})^{n} = {num(key)}.")
    P = {"kind": "nlf_exp_steps_easy1", "a": [a.numerator, a.denominator],
         "f": [f.numerator, f.denominator], "n": n}
    return value_item("nlfunc.exp_steps_easy1", "a doubling count step by step", "easy",
                      seed, stem, key, mistakes, rng, P, why, signed=False)
