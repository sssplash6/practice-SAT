"""Geometry and Trigonometry -> Right Triangles and Trigonometry.

Thirty-three official items, nineteen of them hard, collapsed into nineteen
templates in four families: the sides of a right triangle and the two special
triangles; the three ratios and the named mistakes students make with them;
similar right triangles, where the correspondence the stem prints is part of
the mathematics; and the composite figures in which one right triangle sits
inside another.

Two things run through all of it. Nothing floats -- a 5√3 leg, a √2/2 sine and
a 58 + 58√2 perimeter all stay exact to the printed page, the last of them in
`exact.Surd`, written here and since promoted, because `Exact` holds
`coef · π^e · √rad` and not a rational added to a radical. And every figure
is drawn to scale from the item's own parameters, right-angle mark included,
so `option_check.py` can read the picture back off the pixels and ask whether
it still agrees with the answer.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import composite as C
from .families import corrected as K
from .families import corrected_trig as KT
from .families import easy as Y
from .families import medium as D
from .families import practice as B
from .families import stories as T
from .families import ratios as R
from .families import sides as S
from .families import similar as M
from .families import supply as U
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "rtt.hypotenuse_grid": U.hypotenuse_grid,
    "rtt.missing_leg_grid": U.leg_grid,
    "rtt.sine_ratio_grid": U.sine_grid,
    "rtt.pythagoras": S.pythagoras,
    "rtt.leg_expression": S.leg_expression,
    "rtt.rectangle_diagonal": S.rectangle_diagonal,
    "rtt.special_triangle": S.special_triangle,
    "rtt.special_perimeter": S.special_perimeter,
    "rtt.equilateral_logo": S.equilateral_logo,
    "rtt.trig_ratio": R.trig_ratio,
    "rtt.ratio_to_side": R.ratio_to_side,
    "rtt.cofunction_match": R.cofunction_match,
    "rtt.cofunction_angles": R.cofunction_angles,
    "rtt.complement_tangent": R.complement_tangent,
    "rtt.complement_ratio": R.complement_ratio,
    "rtt.split_right_angle": R.split_right_angle,
    "rtt.similar_ratio": M.similar_ratio,
    "rtt.similar_side": M.similar_side,
    "rtt.similar_sides_ratio": M.similar_sides_ratio,
    "rtt.altitude_special": C.altitude_special,
    "rtt.nested_similar": C.nested_similar,
    "rtt.parallel_similar": C.parallel_similar,
    # math wave m1: wording siblings (_alt) and the easy tier (_easy)
    "rtt.hypotenuse_grid_alt1": T.hypotenuse_alt1,
    "rtt.hypotenuse_grid_alt2": T.hypotenuse_alt2,
    "rtt.missing_leg_grid_alt1": T.leg_alt1,
    "rtt.missing_leg_grid_alt2": T.leg_alt2,
    "rtt.sine_ratio_grid_alt1": T.sine_alt1,
    "rtt.sine_ratio_grid_alt2": T.sine_alt2,
    "rtt.rectangle_diagonal_alt1": T.rectangle_alt1,
    "rtt.rectangle_diagonal_alt2": T.rectangle_alt2,
    "rtt.equilateral_logo_alt1": T.logo_alt1,
    "rtt.equilateral_logo_alt2": T.logo_alt2,
    "rtt.special_triangle_easy1": Y.special_triangle_easy1,
    "rtt.trig_ratio_easy1": Y.trig_ratio_easy1,
    "rtt.similar_ratio_easy1": Y.similar_ratio_easy1,
    # math wave m1: new kinds from the Bluebook practice tests
    "rtt.right_area": B.right_area,
    "rtt.special_ratio": B.special_ratio,
    "rtt.scaled_hypotenuse": B.scaled_hypotenuse,
    "rtt.hypotenuse_radicand": B.hypotenuse_radicand,
    "rtt.cofunction_expression": B.cofunction_expression,
    "rtt.ratio_perimeter": B.ratio_perimeter,
    "rtt.equilateral_radical": B.equilateral_radical,
    "rtt.letters_expression": B.letters_expression,
    "rtt.decimal_leg": B.decimal_leg,
    "rtt.complement_value": B.complement_value,
    "rtt.side_expression": B.side_expression,
    "rtt.altitude_tangent": B.altitude_tangent,
    # math wave m2: the medium tier (two steps, or one translation from words)
    "rtt.cofunction_angles_med1": D.cofunction_angles_med1,
    "rtt.equilateral_radical_med1": D.equilateral_radical_med1,
    "rtt.ratio_to_side_alt1": D.ratio_to_side_alt1,
    # meeting 2026-12-07 task 5: corrected siblings, each served in its parent's
    # place (satbank/serving.py REPLACED); the rectangle and logo ones stand in
    # for a parent and its two wording siblings
    "rtt.rectangle_diagonal_alt3": K.rectangle_diagonal_alt3,
    "rtt.equilateral_logo_alt3": K.equilateral_logo_alt3,
    "rtt.special_triangle_alt1": K.special_triangle_alt1,
    "rtt.special_triangle_easy1_alt1": K.special_triangle_easy1_alt1,
    "rtt.complement_value_alt1": K.complement_value_alt1,
    "rtt.ratio_perimeter_alt1": K.ratio_perimeter_alt1,
    "rtt.scaled_hypotenuse_alt1": K.scaled_hypotenuse_alt1,
    "rtt.cofunction_angles_alt1": K.cofunction_angles_alt1,
    "rtt.trig_ratio_alt1": KT.trig_ratio_alt1,
    "rtt.trig_ratio_easy1_alt1": KT.trig_ratio_easy1_alt1,
}

TOPIC = Topic(
    slug="right_triangles_and_trigonometry",
    name="Right Triangles and Trigonometry",
    domain="Geometry and Trigonometry",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
