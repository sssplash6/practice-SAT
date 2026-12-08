"""Two more hard kinds for Linear Equations in Two Variables (wave m2, D follow-up).

Both are modelled on official item 3.3 (ax + by = b with 0 < a < b: which graph
could it be?), the one hard skill no template reached: the equation has letters
for its coefficients, and the question is answered by reasoning about what the
letters force on the graph, not by computing a number. 3.3 itself is excluded
from `sources.py` because its options are pictures; these ask the same thing in
words the page can print.

  le2.constants_to_graph    letters with a stated order (0 < p < q) in an equation;
                            which statement about the intercept and the slope is
                            true (3.3)
  le2.graph_constant_signs  a drawn line is the graph of ax + by = c with the sign
                            of b given; which signs must a and c have (3.3 read the
                            other way, with 3.12's constants in the equation)

Nothing here is called by an original template, and no helper an original
template uses is changed.
"""

from __future__ import annotations

import random
from fractions import Fraction as Q

from ....figures import coordinate_grid
from ....item import Item, ItemError, Mis
from ..common import MINUS, _hands_the_key_over, sig, text_item

__all__ = ["constants_to_graph", "graph_constant_signs"]


def _guarded(item: Item) -> Item:
    if _hands_the_key_over(item.choices, item.answer):
        raise ItemError("the printed options would hand the key over")
    return item


def _region(v: Q) -> str:
    if v == 1:
        return "one"
    if v == -1:
        return "minus_one"
    if v > 1:
        return "gt1"
    if v > 0:
        return "0to1"
    if v > -1:
        return "-1to0"
    return "lt-1"


# ================================================== le2.constants_to_graph

LETTER_PAIRS = [("a", "b"), ("p", "q"), ("j", "k"), ("m", "n"), ("r", "s"), ("c", "d"),
                ("u", "w")]

SLOPE_TEXT = {"lt-1": f"its slope is less than {MINUS}1",
              "-1to0": f"its slope is between {MINUS}1 and 0",
              "0to1": "its slope is between 0 and 1",
              "gt1": "its slope is greater than 1"}
ICPT_TEXT = {
    "y": {"one": "It crosses the y-axis at (0, 1)",
          "minus_one": f"It crosses the y-axis at (0, {MINUS}1)",
          "gt1": "It crosses the y-axis above the point (0, 1)",
          "0to1": "It crosses the y-axis between (0, 0) and (0, 1)",
          "-1to0": f"It crosses the y-axis between (0, {MINUS}1) and (0, 0)",
          "lt-1": f"It crosses the y-axis below the point (0, {MINUS}1)"},
    "x": {"one": "It crosses the x-axis at (1, 0)",
          "minus_one": f"It crosses the x-axis at ({MINUS}1, 0)",
          "gt1": "It crosses the x-axis to the right of the point (1, 0)",
          "0to1": "It crosses the x-axis between (0, 0) and (1, 0)",
          "-1to0": f"It crosses the x-axis between ({MINUS}1, 0) and (0, 0)",
          "lt-1": f"It crosses the x-axis to the left of the point ({MINUS}1, 0)"},
}
FLIP_MAG = {"gt1": "0to1", "0to1": "gt1", "-1to0": "lt-1", "lt-1": "-1to0"}
FLIP_SIGN = {"gt1": "lt-1", "lt-1": "gt1", "0to1": "-1to0", "-1to0": "0to1",
             "one": "minus_one", "minus_one": "one"}

CTG_FRAMES = [
    "{eq}\nIn the given equation, {l1} and {l2} are constants, and {cond}. Which of the "
    "following statements about the graph of the equation in the xy-plane is true?",
    "{eq}\nThe constants {l1} and {l2} in the equation above satisfy {cond}. Which "
    "statement describes the graph of the equation in the xy-plane?",
]


def constants_to_graph(rng: random.Random, seed: int, *, letters=None, small=None,
                       cx=None, sy=None, rl=None, sr=None, focus=None, order=None,
                       frame=None) -> Item:
    """Slope -cx/(sy*cy) and intercept sr*rl/(...) are ratios of the letters, so the
    stated order of the letters decides which side of 1 each ratio falls."""
    l1, l2 = letters or rng.choice(LETTER_PAIRS)
    small = small or rng.choice([l1, l2])
    big = l2 if small == l1 else l1
    cx = cx or rng.choice([l1, l2])
    cy = l2 if cx == l1 else l1
    sy = sy if sy is not None else rng.choice([1, -1])
    rl = rl or rng.choice([l1, l2])
    sr = sr if sr is not None else rng.choice([1, 1, -1])
    focus = focus or rng.choice(["y", "x"])
    order = order or rng.choice(["xy", "xy", "yx"])
    # any values with 0 < small < big decide the same regions; these are one such
    val = {small: Q(2), big: Q(5)}
    slope = -val[cx] / (sy * val[cy])
    icpt = sr * val[rl] / (sy * val[cy] if focus == "y" else val[cx])
    s_reg, i_reg = _region(slope), _region(icpt)

    rhs = f"{MINUS if sr < 0 else ''}{rl}"
    if order == "xy":
        eq = f"{cx}x {'+' if sy > 0 else MINUS} {cy}y = {rhs}"
    else:
        eq = f"{'' if sy > 0 else MINUS}{cy}y + {cx}x = {rhs}"
    cond = f"0 < {small} < {big}"

    def opt(ir, sr_):
        return (f"{ICPT_TEXT[focus][ir]}, and {SLOPE_TEXT[sr_]}.", sig("g", ir, sr_))
    key, ks = opt(i_reg, s_reg)
    axis = "y" if focus == "y" else "x"
    pool = [Mis("inverted the ratio of the two constants in the slope, so it came out "
                + ("steeper" if abs(slope) < 1 else "less steep") + " than it is",
                opt(i_reg, FLIP_MAG[s_reg])),
            Mis(f"lost a sign when solving for the {axis}-intercept",
                opt(FLIP_SIGN[i_reg], s_reg)),
            Mis("dropped the negative sign in the slope, which is minus the coefficient "
                "of x over the coefficient of y", opt(i_reg, FLIP_SIGN[s_reg]))]
    if i_reg in FLIP_MAG:
        pool.append(Mis(f"inverted the ratio of the two constants in the "
                        f"{axis}-intercept", opt(FLIP_MAG[i_reg], s_reg)))
    fr = rng.randrange(len(CTG_FRAMES)) if frame is None else frame
    stem = CTG_FRAMES[fr].format(eq=eq, l1=l1, l2=l2, cond=cond)
    # the rationale, with every ratio written in lowest letters and its sign outside
    neg_slope = sy > 0                             # slope = -cx/(sy*cy)
    slope_txt = f"{MINUS if neg_slope else ''}{cx}/{cy}"
    den = cy if focus == "y" else cx
    den_sign = sy if focus == "y" else 1
    i_neg = (sr * den_sign) < 0
    if rl == den:
        icpt_txt = f"exactly {MINUS if i_neg else ''}1"
    else:
        icpt_txt = (f"{MINUS if i_neg else ''}{rl}/{den}, whose size is "
                    f"{'more' if rl == big else 'less'} than 1 because {rl} is the "
                    f"{'larger' if rl == big else 'smaller'} constant")
    why = (f"Solved for y, the slope is {slope_txt}, whose size is "
           f"{'less' if cx == small else 'more'} than 1 because {cx} is the "
           f"{'smaller' if cx == small else 'larger'} constant. Setting "
           f"{'x' if focus == 'y' else 'y'} = 0 gives the {axis}-intercept: "
           f"{icpt_txt}.")
    P = {"kind": "le2_constants_to_graph", "small": small, "big": big, "cx": cx,
         "cy": cy, "sy": sy, "rl": rl, "sr": sr, "focus": focus}
    return _guarded(text_item(
        "le2.constants_to_graph", "a graph from constraints on the constants", "hard",
        seed, stem, key, ks, pool, rng, P, why))


# ================================================== le2.graph_constant_signs

LETTER_TRIPLES = [("a", "b", "c"), ("p", "q", "r"), ("r", "s", "t"), ("j", "k", "n"),
                  ("d", "e", "f")]
SLOPES = [Q(1, 2), Q(1), Q(2), Q(1, 3), Q(3), Q(2, 3), Q(3, 2), Q(3, 4), Q(4, 3)]

GCS_FRAMES = [
    "The graph of the equation {A}x + {B}y = {C} in the xy-plane is shown, where {A}, "
    "{B}, and {C} are constants. If {B} {rel} 0, which of the following must be true?",
    "In the xy-plane shown, the line is the graph of {A}x + {B}y = {C}, where {A}, {B}, "
    "and {C} are constants and {B} {rel} 0. Which of the following must be true?",
]


def graph_constant_signs(rng: random.Random, seed: int, *, letters=None, m=None, b0=None,
                         bpos=None, frame=None) -> Item:
    """y = -(a/b)x + c/b: with the sign of b known, the drawn slope fixes the sign of a
    and the drawn y-intercept fixes the sign of c."""
    A, B, C = letters or rng.choice(LETTER_TRIPLES)
    M = Q(m) if m is not None else rng.choice(SLOPES) * rng.choice([1, -1])
    B0 = int(b0 if b0 is not None else rng.choice([rng.randint(2, 6),
                                                   -rng.randint(2, 6)]))
    bpos = rng.random() < 0.5 if bpos is None else bpos
    xs = [x for x in range(-9, 10) if (M * x).denominator == 1 and abs(M * x + B0) <= 9]
    if 0 not in xs or max(xs) - min(xs) < 4 or not min(xs) < 0 < max(xs):
        raise ItemError("the drawn line must cross the y-axis inside a readable grid, "
                        "not stop on it")
    p1, p2 = (min(xs), int(M * min(xs) + B0)), (max(xs), int(M * max(xs) + B0))
    fig = coordinate_grid(-10, 10, -10, 10, segments=[(p1, p2)])
    sb = 1 if bpos else -1
    sa = -sb * (1 if M > 0 else -1)                  # slope = -a/b
    sc = sb * (1 if B0 > 0 else -1)                  # y-intercept = c/b

    def opt(x, z):
        return (f"{A} {'>' if x > 0 else '<'} 0 and {C} {'>' if z > 0 else '<'} 0",
                sig("signs", x, z))
    key, ks = opt(sa, sc)
    if bpos:
        pool = [Mis(f"took the sign of {A} from the slope, but the slope is "
                    f"{MINUS}{A}/{B}", opt(-sa, sc)),
                Mis(f"treated the equation as {A}x + {B}y + {C} = 0, which reverses the "
                    f"sign of {C}", opt(sa, -sc)),
                Mis(f"took the sign of {A} from the slope and also reversed the sign of "
                    f"{C}", opt(-sa, -sc))]
    else:
        pool = [Mis(f"ignored that {B} is negative, which reverses the signs of both "
                    f"{A} and {C}", opt(-sa, -sc)),
                Mis(f"used the sign of {B} for {C} but treated {B} as positive when "
                    f"finding {A}", opt(-sa, sc)),
                Mis(f"used the sign of {B} for {A} but treated {B} as positive when "
                    f"finding {C}", opt(sa, -sc))]
    fr = rng.randrange(len(GCS_FRAMES)) if frame is None else frame
    stem = GCS_FRAMES[fr].format(A=A, B=B, C=C, rel=">" if bpos else "<")
    why = (f"Solved for y, the equation is y = {MINUS}({A}/{B})x + {C}/{B}. The line "
           f"{'rises' if M > 0 else 'falls'}, so {MINUS}{A}/{B} is "
           f"{'positive' if M > 0 else 'negative'}, and it crosses the y-axis "
           f"{'above' if B0 > 0 else 'below'} the origin, so {C}/{B} is "
           f"{'positive' if B0 > 0 else 'negative'}. With {B} "
           f"{'positive' if bpos else 'negative'}, {A} is "
           f"{'positive' if sa > 0 else 'negative'} and {C} is "
           f"{'positive' if sc > 0 else 'negative'}.")
    P = {"kind": "le2_graph_constant_signs", "seg": [list(p1), list(p2)], "bpos": bpos}
    return _guarded(text_item(
        "le2.graph_constant_signs", "constants read from a graph", "hard", seed, stem,
        key, ks, pool, rng, P, why, figure=fig))
