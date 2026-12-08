"""Geometry and Trigonometry -> Area and Volume.

The first topic, and the pattern the rest follow: 19 templates in six
families, an independently written solver for every one of them, and the 59
official items encoded as the parameters that reproduce them.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import alts as A
from .families import alts_m2 as A2
from .families import tiers_m2 as T2
from .families import traps_t5 as F
from .families import scenario_t8 as SC8
from .families import scenario_w3 as SW3
from .families import coordinate as C
from .families import easy as Y
from .families import measure as M
from .families import newkinds as N
from .families import scaling as S
from .families import special as X
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "measure.forward": M.forward,
    "measure.inverse": M.inverse,
    "similar.linear": S.similar_linear,
    "similar.area": S.similar_area,
    "scaling.solid": S.solid_scaling,
    "scaling.percent": S.percent_change,
    "coord.circle_3pt": C.circle_from_points,
    "coord.triangle_area": C.triangle_from_points,
    "coord.square_diagonals": C.square_on_axes,
    "coord.leg_from_area": C.leg_from_area,
    "expression.measure": X.expression_measure,
    "expression.symbolic_volume": X.symbolic_volume,
    "context.remaining_volume": X.remaining_volume,
    "context.combined_area": X.combined_area,
    "context.missing_side": X.missing_side,
    "context.container_percent": X.container_percent,
    "circle.equal_area_square": X.equal_area_square,
    "circle.convert": X.circle_convert,
    "context.formula_solve": X.formula_solve,
    # math wave m1: wording siblings (A) and the easy tier (B)
    "context.combined_area_alt1": A.combined_area_alt1,
    "context.missing_side_alt1": A.missing_side_alt1,
    "expression.measure_alt1": A.expression_measure_alt1,
    "circle.convert_alt1": A.circle_convert_alt1,
    "context.remaining_volume_alt1": A.remaining_volume_alt1,
    "context.container_percent_alt1": A.container_percent_alt1,
    "expression.symbolic_volume_alt1": A.symbolic_volume_alt1,
    "scaling.solid_alt1": A.solid_scaling_alt1,
    "measure.forward_easy1": Y.flat_forward_easy1,
    "measure.forward_easy2": Y.prism_volume_easy2,
    "measure.forward_easy3": Y.triangle_area_easy3,
    "measure.inverse_easy1": Y.flat_inverse_easy1,
    "circle.convert_easy1": Y.circle_convert_easy1,
    # math wave m1 C2: new kinds found in the Bluebook practice tests
    "context.removed_area": N.removed_area,
    "context.open_box": N.open_box,
    "context.flux_squares": N.flux_squares,
    "context.glued_prisms": N.glued_prisms,
    "context.cube_minus_sphere": N.cube_minus_sphere,
    "similar.solid_sum": N.similar_solid_sum,
    "expression.prism_surface": N.prism_surface,
    # math wave m2: wording siblings of the Bluebook new kinds (F)
    "context.flux_squares_alt1": A2.flux_squares_alt1,
    "context.glued_prisms_alt1": A2.glued_prisms_alt1,
    "expression.prism_surface_alt1": A2.prism_surface_alt1,
    "similar.solid_sum_alt1": A2.similar_solid_sum_alt1,
    # math wave m2: medium depth (D), with wording siblings of medium templates
    "measure.forward_med1": T2.cylinder_volume_med1,
    "measure.inverse_med1": T2.cylinder_inverse_med1,
    "measure.inverse_med2": T2.square_chain_med2,
    "context.container_percent_med1": T2.container_percent_med1,
    "similar.area_alt1": T2.similar_area_alt1,
    "context.open_box_alt1": T2.open_box_alt1,
    "context.tri_prism_volume": T2.tri_prism_volume,
    "circle.convert_med1": T2.circle_area_med1,
    "similar.linear_med1": T2.similar_linear_med1,
    "circle.equal_area_square_med1": T2.equal_area_square_med1,
    # math wave m2: easy kinds that keep the easy share above its floor
    "measure.forward_easy4": T2.relational_rect_easy4,
    "similar.linear_easy1": T2.similar_linear_easy1,
    "similar.linear_easy2": T2.similar_linear_easy2,
    "measure.inverse_easy2": T2.prism_edge_easy2,
    "expression.prism_volume": T2.prism_volume_expr,
    # meeting 2026-12-07 task 5: corrected siblings that replace their parent in
    # serving (satbank/serving.py REPLACED); the parents still generate by seed
    "context.removed_area_alt1": F.removed_area_alt1,
    "context.open_box_alt2": F.open_box_alt2,
    "context.flux_squares_alt2": F.flux_squares_alt2,
    "context.glued_prisms_alt2": F.glued_prisms_alt2,
    "context.cube_minus_sphere_alt1": F.cube_minus_sphere_alt1,
    "context.combined_area_alt2": F.combined_area_alt2,
    "context.combined_area_alt3": F.combined_area_alt3,
    "circle.convert_alt2": F.circle_convert_alt2,
    "circle.equal_area_square_alt1": F.equal_area_square_alt1,
    "coord.leg_from_area_alt1": F.leg_from_area_alt1,
    "measure.forward_easy1_alt1": F.flat_forward_easy1_alt1,
    "measure.inverse_easy1_alt1": F.flat_inverse_easy1_alt1,
    "similar.linear_alt1": F.similar_linear_alt1,
    "similar.area_alt2": F.similar_area_alt2,
    # meeting 2026-12-07, task 3 group T8: a scenario sibling that serves in a share
    # of the parent's draws (satbank/serving.py VARIANTS; families/scenario_t8.py)
    "context.container_percent_alt2": SC8.container_percent_alt2,
    "expression.symbolic_volume_alt2": SC8.symbolic_volume_alt2,
    "measure.forward_alt1": SC8.forward_alt1,
    # meeting 2026-12-07 task 3 wave 3 group W3g: scenario sibling (families/scenario_w3.py)
    "circle.equal_area_square_alt2": SW3.equal_area_square_alt2,
}

TOPIC = Topic(
    slug="area_and_volume",
    name="Area and Volume",
    domain="Geometry and Trigonometry",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
