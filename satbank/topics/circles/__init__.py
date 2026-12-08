"""Geometry and Trigonometry -> Circles.

Thirty-two official items across three tiers, collapsed into sixteen
templates in three families: the arc-to-circumference proportion and the
places the source hides it, angle measure in degrees and radians, and the
circle in the xy-plane -- its equation, the points around it, and what
happens to the equation when the circle moves.
"""

from __future__ import annotations

from ...topic import Topic
from .audit import AUDITS
from .families import angles as G
from .families import arc as A
from .families import bluebook_kinds as B
from .families import context as X
from .families import corrected as K
from .families import depth as D
from .families import equation as Q
from .families import supply as U
from .families import scenario_w2 as SW2
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "circles.radius_from_circumference": U.radius_from_circumference,
    "circles.diameter_from_area": U.diameter_from_area,
    "circles.arc": A.arc,
    "circles.arc_pair": A.arc_pair,
    "circles.arc_fraction": A.arc_fraction,
    "circles.arc_angle": A.arc_angle,
    "circles.chord_angle": A.chord_angle,
    "circles.sector": A.sector,
    "circles.degree_radian": G.degree_radian,
    "circles.unit_circle_angle": G.unit_circle_angle,
    "circles.coterminal": G.coterminal,
    "circles.exact_trig": G.exact_trig,
    "circles.equation_read": Q.equation_read,
    "circles.equation_write": Q.equation_write,
    "circles.point_on": Q.point_on,
    "circles.interior": Q.interior,
    "circles.tangent_slope": Q.tangent_slope,
    "circles.transform": Q.transform,
    # math wave m1: wording siblings and the easy tier
    "circles.radius_from_circumference_alt1": X.radius_from_circumference_alt1,
    "circles.radius_from_circumference_alt2": X.radius_from_circumference_alt2,
    "circles.diameter_from_area_alt1": X.diameter_from_area_alt1,
    "circles.diameter_from_area_alt2": X.diameter_from_area_alt2,
    "circles.sector_alt1": X.sector_alt1,
    "circles.arc_easy1": X.arc_easy1,
    "circles.equation_read_easy1": X.equation_read_easy1,
    "circles.radius_from_circumference_easy1": X.radius_from_circumference_easy1,
    # math wave m1: new kinds from the Bluebook practice tests
    "circles.exact_tan": B.exact_tan,
    "circles.point_range": B.point_range,
    "circles.inscribed_rectangle": B.inscribed_rectangle,
    "circles.inscribed_square": B.inscribed_square,
    "circles.tangent_point": B.tangent_point,
    "circles.shift_and_scale": B.shift_and_scale,
    "circles.right_chord": B.right_chord,
    "circles.center_radius": B.center_radius,
    "circles.radii_triangle": B.radii_triangle,
    "circles.radian_sum": B.radian_sum,
    "circles.diameters_arcs": B.diameters_arcs,
    "circles.axis_tangent": B.axis_tangent,
    "circles.diameter_endpoints": B.diameter_endpoints,
    # math wave m2: difficulty depth (hard tier, and two easy to keep easy at 30%)
    "circles.arc_hard1": D.arc_hard1,
    "circles.arc_pair_hard1": D.arc_pair_hard1,
    "circles.diameters_arcs_hard1": D.diameters_arcs_hard1,
    "circles.inscribed_square_hard1": D.inscribed_square_hard1,
    "circles.axis_tangent_hard1": D.axis_tangent_hard1,
    "circles.diameter_endpoints_hard1": D.diameter_endpoints_hard1,
    "circles.diameter_endpoints_easy1": D.diameter_endpoints_easy1,
    "circles.point_on_easy1": D.point_on_easy1,
    # meeting 2026-12-07 task 5: corrected siblings, served in the parent's place
    "circles.arc_fraction_alt1": K.arc_fraction_alt1,
    "circles.arc_hard1_alt1": K.arc_hard1_alt1,
    "circles.diameter_endpoints_alt1": K.diameter_endpoints_alt1,
    "circles.diameters_arcs_alt1": K.diameters_arcs_alt1,
    "circles.radian_sum_alt1": K.radian_sum_alt1,
    "circles.right_chord_alt1": K.right_chord_alt1,
    "circles.sector_alt2": K.sector_alt2,
    "circles.sector_alt3": K.sector_alt3,
    # task 3 wave 2: scenario sibling (families/scenario_w2.py)
    "circles.radius_from_circumference_alt3": SW2.radius_from_circumference_alt3,
}

TOPIC = Topic(
    slug="circles",
    name="Circles",
    domain="Geometry and Trigonometry",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
