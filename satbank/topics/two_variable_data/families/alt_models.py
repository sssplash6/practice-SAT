"""New wording for the model-choice templates (math wave m1, item A).

Siblings of `best_model` and `invest_compare` in `models.py`: the same
mathematics and the same named wrong answers in new situations. The option
texts keep the parents' forms (a quadratic in x; the four sentences about two
accounts), so `audit.py` and `option_check.py` read them exactly as before. The
bodies are copies reading their own context lists, so the parents make exactly
the items they always made.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....exact import E
from ....item import Item, ItemError, Mis, assemble_text
from ....plot import chart_scatter
from ..common import count_word, num_str, pick, q
from .models import _read_quad, invest_order_why, quad_text

__all__ = ["best_model_alt1", "invest_compare_alt1"]


# --------------------------------------------------- which curve fits the dots

# y = a(x − h)² + k written out as ax² + bx + c: a from alist, h from hlist, and
# c (the constant term) from crange; the points run from x_lo in steps of dx.
MODEL_ALT = [
    dict(intro="A cable hangs between two towers. The scatterplot shows the height y, in "
               "meters, of the cable above the ground at a horizontal distance of x meters "
               "from the first tower.",
         ask="Which of the following equations best models the data?",
         title="Height of a Hanging Cable", xlabel="Distance from first tower (meters)",
         ylabel="Height (meters)", xstep=10, xlabel_every=2, ystep=5, ylabel_every=2,
         x_lo=10, dx=10, n=10, alist=(Q(1, 100), Q(1, 200)), hlist=(40, 50, 60),
         crange=(30, 60), res=2),
    dict(intro="A factory manager found that the average cost of making each item depends "
               "on how many items are made in a day. The scatterplot shows the average "
               "cost y, in dollars, per item when x hundred items are made in a day.",
         ask="Of the following, which equation best models the data in the scatterplot?",
         title="Average Cost per Item", xlabel="Items made (hundreds)",
         ylabel="Average cost per item (dollars)", xstep=1, xlabel_every=1, ystep=5,
         ylabel_every=2, x_lo=1, dx=1, n=10, alist=(1, 2), hlist=(4, 5, 6),
         crange=(80, 110), res=2),
    dict(intro="An agricultural researcher applied different amounts of fertilizer x, in "
               "hundreds of pounds per acre, to test plots of corn and recorded the yield "
               "y, in bushels per acre, of each plot.",
         ask="Which of the following is the best model for the data in the scatterplot?",
         title="Fertilizer and Corn Yield", xlabel="Fertilizer (hundreds of pounds per acre)",
         ylabel="Yield (bushels per acre)", xstep=1, xlabel_every=1, ystep=10,
         ylabel_every=2, x_lo=Q(1, 2), dx=Q(1, 2), n=10, alist=(-6, -8, -10),
         hlist=(2, Q(5, 2), 3), crange=(100, 120), res=4),
    dict(intro="A biologist measured the water temperature y, in degrees Celsius (°C), of "
               "a pond x hours after sunrise on a summer day.",
         ask="Of the following equations, which best models the data in the scatterplot?",
         title="Pond Temperature", xlabel="Time after sunrise (hours)",
         ylabel="Water temperature (°C)", xstep=1, xlabel_every=2, ystep=2,
         ylabel_every=2, x_lo=1, dx=1, n=13, alist=(Q(-1, 10), Q(-1, 5)),
         hlist=(7, 8, 9), crange=(12, 16), res=Q(1, 2)),
    dict(intro="Park staff counted the number of people y in a city park x hours after "
               "the park opened one Saturday.",
         ask="Which of the following equations best models the data?",
         title="People in a Park", xlabel="Time after opening (hours)",
         ylabel="Number of people", xstep=1, xlabel_every=2, ystep=20, ylabel_every=2,
         x_lo=1, dx=1, n=12, alist=(-4, -5), hlist=(5, 6, 7), crange=(40, 60), res=8),
    dict(intro="A diver jumps upward from a platform above a pool. The scatterplot shows "
               "the diver's height y, in meters, above the water x seconds after leaving "
               "the platform.",
         ask="Which of the following is the best model for the data?",
         title="Height of a Diver", xlabel="Time (seconds)", ylabel="Height (meters)",
         xstep=Q(1, 5), xlabel_every=2, ystep=1, ylabel_every=2, x_lo=Q(1, 5),
         dx=Q(1, 5), n=10, alist=(-5,), hlist=(Q(3, 4), 1), crange=(8, 10), res=Q(1, 2)),
    dict(intro="Water from a fountain's nozzle travels in an arc. The scatterplot shows the "
               "height y, in feet, of the stream of water above the ground at a horizontal "
               "distance of x feet from the nozzle.",
         ask="Of the following, which is the best model for the data in the scatterplot?",
         title="Arc of a Fountain", xlabel="Horizontal distance (feet)",
         ylabel="Height (feet)", xstep=1, xlabel_every=2, ystep=1, ylabel_every=2,
         x_lo=1, dx=1, n=10, alist=(Q(-1, 4), Q(-1, 5)), hlist=(4, 5, 6),
         crange=(2, 4), res=Q(1, 2)),
]


def best_model_alt1(rng: random.Random, seed: int, *, ctx=None, a=None, b=None, c=None,
                    b2=None, c2=None, xs=None, jitter=None, wrongs=None) -> Item:
    """A parabola of points, and the four quadratics one of which drew it."""
    d = MODEL_ALT[rng.randrange(len(MODEL_ALT))] if ctx is None else MODEL_ALT[ctx]
    a = q(a) if a is not None else q(rng.choice(d["alist"]))
    if a == 0:
        raise ItemError("that is not a quadratic model")
    if b is None:
        b = -2 * a * q(rng.choice(d["hlist"]))
    b = q(b)
    c = q(c) if c is not None else Q(rng.randint(*d["crange"]))
    if c == 0:
        raise ItemError("a model through the origin cannot show its intercept")
    n = d["n"]
    xs = [q(d["x_lo"]) + q(d["dx"]) * i for i in range(n)] if xs is None else list(map(q, xs))
    f = lambda t: a * t * t + b * t + c
    jitter = q(jitter) if jitter is not None else q(d["res"]) / 4
    pts = [(x, f(x) + jitter * rng.choice((-1, 0, 0, 1))) for x in xs]
    if min(p[1] for p in pts) <= 0:
        raise ItemError("a reading below zero is not one of these charts")

    key = quad_text(a, b, c)
    pool = {
        "c_sign": ("gave the constant term the wrong sign", quad_text(a, b, -c)),
        "a_sign": ("opened the parabola the wrong way", quad_text(-a, b, c)),
        "ac_sign": ("opened the parabola the wrong way and flipped the constant term",
                    quad_text(-a, b, -c)),
        "bc_sign": ("moved the vertex to the wrong side and flipped the constant term",
                    quad_text(a, -b, -c)),
        "ab_sign": ("opened the parabola the wrong way and moved the vertex to the "
                    "wrong side", quad_text(-a, -b, c)),
        "alt": ("put the vertex in the wrong place",
                quad_text(a, b2, c2) if b2 is not None and c2 is not None else None),
        "alt_c_sign": ("put the vertex in the wrong place and flipped the constant term",
                       quad_text(a, b2, -q(c2))
                       if b2 is not None and c2 is not None else None),
    }
    order = ["c_sign", "a_sign", "ac_sign", "bc_sign", "ab_sign", "alt", "alt_c_sign"]
    mistakes = pick(pool, order, wrongs)
    ys = [p[1] for p in pts]
    spread = max(ys) - min(ys)
    for miss in mistakes:
        aa, bb, cc = _read_quad(miss.value)
        if max(abs(aa * x * x + bb * x + cc - y) for x, y in pts) < spread / 4:
            raise ItemError(f"the model {miss.value!r} is too close to the data to be "
                            f"wrong")
    choices, reasons, letter = assemble_text(key, mistakes, rng)

    step = q(d["ystep"])
    lo, hi = min(ys), max(ys)
    y0 = (lo // step - 1) * step
    y1 = (hi // step + 1 + (1 if hi % step else 0)) * step
    if lo >= 0 and y0 < 0:
        y0 = Q(0)
    fig = chart_scatter(pts, x0=q(d["x_lo"]) - q(d["dx"]), x1=xs[-1] + q(d["dx"]),
                        y0=y0, y1=y1, xstep=d["xstep"], ystep=step,
                        xlabel_every=d["xlabel_every"], ylabel_every=d["ylabel_every"],
                        xlabel=d["xlabel"], ylabel=d["ylabel"], title=d["title"])
    P = dict(kind="tvdata.best_model_alt1", a=str(a), b=str(b), c=str(c),
             xs=[str(x) for x in xs], ys=[str(v) for v in ys], texts=list(choices))
    stem = f"{d['intro'].format(n=count_word(n))} {d['ask']}".strip()
    return Item("tvdata.best_model_alt1", "choosing a model", "easy", seed, stem, "mcq",
                E(0), letter,
                f"The dots meet the vertical axis near {num_str(c)} and turn at "
                f"x = {num_str(-b / (2 * a))}.",
                choices, reasons, list(choices), figure=fig, params=P)


# ------------------------------------------ compound interest against a fee

# The two names head the table rows and open the four sentences, so they are
# names a sentence can start with and end with alike.
INVEST_ALT = [
    dict(intro="Ana and Ben each opened a savings account, as shown in the table. The "
               "interest on Ana's account is compounded once per year, and neither of them "
               "adds money to or takes money from the accounts.",
         ask="Which of the following is true about the money the two accounts earn each "
             "year?",
         names=("Ana's account", "Ben's account"), head=("Opening deposit", "Yearly growth")),
    dict(intro="A school's booster club split its savings between two investments, "
               "described in the table. Investment 1 earns interest that is compounded "
               "annually.",
         ask="Which statement about the two investments is true?",
         names=("Investment 1", "Investment 2"), head=("Amount", "Annual earnings")),
    dict(intro="The table shows two plans a worker is considering for saving money for "
               "retirement. In Plan P, interest is compounded once per year, and no money "
               "is added to or taken from either plan.",
         ask="Which of the following is true about the two plans?",
         names=("Plan P", "Plan Q"), head=("Starting amount", "How the balance grows")),
    dict(intro="A small business owner has two options for investing some extra money, as "
               "shown in the table. The interest in Option 1 is compounded yearly, and no "
               "further money will be added to either option.",
         ask="Which of the following is true about the two options?",
         names=("Option 1", "Option 2"), head=("Amount invested", "Increase in value")),
    dict(intro="Grandparents set up a college fund for each of their two grandchildren, Mia "
               "and Leo, as shown in the table. Interest in Mia's fund is compounded once "
               "per year.",
         ask="Which of the following is true about the money the funds earn?",
         names=("Mia's fund", "Leo's fund"), head=("Initial amount", "Yearly increase")),
    dict(intro="A charity placed part of its reserves in Fund R and part in Fund S, as "
               "shown in the table. Fund R earns interest compounded once per year, and the "
               "charity leaves both funds untouched.",
         ask="Which of the following is true about the two funds?",
         names=("Fund R", "Fund S"), head=("Amount placed", "Yearly change")),
    dict(intro="Nadia deposited money in a savings account that earns interest compounded "
               "once per year. Omar deposited money in an account that grows by the same "
               "dollar amount every year. The table shows the details.",
         ask="Which of the following is true about the two accounts?",
         names=("Nadia's account", "Omar's account"), head=("Deposit", "Growth")),
]


def invest_compare_alt1(rng: random.Random, seed: int, *, ctx=None, pa=None, rate=None,
                        pb=None, fee=None) -> Item:
    """Compound interest against a fixed amount per year."""
    d = INVEST_ALT[rng.randrange(len(INVEST_ALT))] if ctx is None else INVEST_ALT[ctx]
    pa = int(pa if pa is not None else rng.randrange(200, 2_100, 100))
    pb = int(pb if pb is not None else rng.randrange(500, 3_100, 100))
    rate = q(rate) if rate is not None else Q(rng.randint(2, 9), 100)
    fee = q(fee) if fee is not None else Q(rng.randrange(10, 120, 5))
    first = q(pa) * rate
    if first == fee:
        raise ItemError("the two accounts earn the same in the first year")
    if first.denominator != 1 or fee.denominator != 1:
        raise ItemError("these balances are not whole numbers of dollars")
    A, B = d["names"]
    S = {
        "always_more": f"{A} always earns more money per year than {B}.",
        "always_less": f"{A} always earns less money per year than {B}.",
        "more_then_less": f"{A} earns more money per year than {B} at first but "
                          f"eventually earns less money per year.",
        "less_then_more": f"{A} earns less money per year than {B} at first but "
                          f"eventually earns more money per year.",
    }
    # The parent names each sentence the same way whatever the numbers are, so
    # "always more" was put down to comparing the amounts invested even when the
    # compounded account started with less. Here each reason fits this draw.
    first_more = q(pa) * rate > fee
    why = {
        "always_more": ("compared only the amounts invested, not what each account earns"
                        if pa > pb else
                        "assumed the interest is larger than the fixed amount from the "
                        "first year on"),
        "always_less": ("compared only the amounts invested, not what each account earns"
                        if pa < pb and first_more else
                        "compared only the first year and assumed nothing changes"
                        if not first_more else
                        "assumed the fixed amount is always larger than the interest"),
        "more_then_less": invest_order_why(A, first_more),
        "less_then_more": "assumed the fixed amount is larger in the first year",
    }
    if first < fee:
        years, earn = 1, first
        while earn <= fee and years <= 25:
            years += 1
            earn = pa * rate * (1 + rate) ** (years - 1)
        if earn <= fee:
            raise ItemError("the compounded account takes longer than a working life "
                            "to overtake the fixed amount")
    shape = "always_more" if first > fee else "less_then_more"
    key = S[shape]
    wrong = [Mis(why[s], S[s]) for s in S if s != shape]
    choices, reasons, letter = assemble_text(key, wrong, rng)
    table = [["", d["head"][0], d["head"][1]],
             [A, f"${pa:,}", f"{num_str(rate * 100)}% annual interest"],
             [B, f"${pb:,}", f"${num_str(fee)} per year"]]
    P = dict(kind="tvdata.invest_compare_alt1", pa=pa, rate=str(rate), pb=pb,
             fee=str(fee), a=A, b=B, texts=list(choices))
    return Item("tvdata.invest_compare_alt1", "comparing models", "hard", seed,
                f"{d['intro']} {d['ask']}", "mcq", E(0), letter,
                f"In the first year {A} earns ${num_str(first)} and {B} earns "
                f"${num_str(fee)}, and what {A} earns grows every year.",
                choices, reasons, list(choices), table=table, params=P)
