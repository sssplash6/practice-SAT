"""Geometry and Trigonometry -> Lines, Angles, and Triangles.

Forty-eight official items in three families. The first is the triangle
itself: the angle sum, the base angles of an isosceles triangle, and the
exterior angle, reached directly in the easy tier and through two or three
crossings in the hard one. The second is parallel lines cut by a transversal,
where the whole question is which of the eight angles is marked. The third is
similarity -- what a scale factor changes, what it leaves alone, and the
proportions that fall out of a line drawn parallel to one side.

The figure carries the question in most of these, so every figure is generated
from the same parameters as the stem and, wherever the geometry allows it,
drawn to scale. `option_check.py` reads the SVG back and measures the drawn
angles, which is the only check in the engine that can see a triangle with the
right answer attached to the wrong vertex.
"""

from __future__ import annotations

from ...multikey import keyed_all
from ...topic import Topic
from .audit import AUDITS
from .families import parallels as L
from .families import similar as M
from .families import stories as N
from .families import bluebook_kinds as K
from .families import corrected as C
from .families import triangles as T
from .families import supply as U
from .families import fillers as F
from .sources import ALL, EXCLUDED

TEMPLATES = {
    "lat.linear_pair_grid": U.linear_pair,
    "lat.isosceles_base_grid": U.isosceles_base,
    "lat.exterior_sum_grid": U.exterior_sum,
    "lat.parallel_angle_algebra_grid": U.parallel_angle_algebra,
    "lat.exterior_angle_algebra_grid": U.exterior_angle_algebra,
    "lat.triangle_sum": T.triangle_sum,
    "lat.isosceles": T.isosceles,
    "lat.isosceles_possible": T.isosceles_possible,
    "lat.angle_algebra": T.angle_algebra,
    "lat.exterior_angle": T.exterior_angle,
    "lat.isosceles_cross": T.isosceles_cross,
    "lat.vertical_isosceles": T.vertical_isosceles,
    "lat.crossing_triangles": T.crossing_triangles,
    "lat.transversal": L.transversal,
    "lat.transversal_proof": L.transversal_proof,
    "lat.transversal_inequality": L.transversal_inequality,
    "lat.eight_angles": L.eight_angles,
    "lat.parallel_triangle": L.parallel_triangle,
    "lat.midsegment_angle": L.midsegment_angle,
    "lat.perp_transversal": L.perp_transversal,
    "lat.two_transversals": L.two_transversals,
    "lat.three_lines_point": L.three_lines_point,
    "lat.three_lines_triangle": L.three_lines_triangle,
    "lat.big_chain": L.big_chain,
    "lat.similar_angle": M.similar_angle,
    "lat.similar_side": M.similar_side,
    "lat.shadow": M.shadow,
    "lat.parallel_segments": M.parallel_segments,
    "lat.ratio_match": M.ratio_match,
    "lat.similar_needed": M.similar_needed,
    "lat.similar_sufficient": M.similar_sufficient,
    "lat.vertical_similar": M.vertical_similar,
    "lat.altitude_legs": M.altitude_legs,
    "lat.geometric_mean": M.geometric_mean,
    "lat.parallel_cut_area": M.parallel_cut_area,
    "lat.area_range": M.area_range,
    "lat.shadow_alt1": N.shadow_alt1,
    "lat.shadow_alt2": N.shadow_alt2,
    "lat.similar_side_alt1": N.similar_side_alt1,
    "lat.similar_side_alt2": N.similar_side_alt2,
    "lat.correspond": K.correspond,
    "lat.vertical_pair": K.vertical_pair,
    "lat.transversal_algebra": K.transversal_algebra,
    "lat.transversal_compare": K.transversal_compare,
    "lat.angle_possible": K.angle_possible,
    "lat.parallel_cut_ratio": K.parallel_cut_ratio,
    "lat.parallel_right_angle": K.parallel_right_angle,
    "lat.parallel_sum_grid": K.parallel_sum_grid,
    "lat.coordinate_similar": K.coordinate_similar,
    "lat.congruent_sufficient": K.congruent_sufficient,
    "lat.scale_factor": K.scale_factor,
    "lat.triangle_marked": K.triangle_marked,
    "lat.four_angles": K.four_angles,
    # meeting 2026-12-07, task 5: corrected siblings, each serving in place of
    # its parent (satbank/serving.py REPLACED)
    "lat.similar_angle_alt1": C.similar_angle_alt1,
    "lat.three_lines_point_alt1": C.three_lines_point_alt1,
    "lat.similar_needed_alt1": C.similar_needed_alt1,
    "lat.angle_possible_alt1": C.angle_possible_alt1,
    "lat.isosceles_cross_alt1": C.isosceles_cross_alt1,
    "lat.transversal_algebra_alt1": C.transversal_algebra_alt1,
    "lat.shadow_alt3": N.shadow_alt3,
    "lat.shadow_alt4": N.shadow_alt4,
    "lat.similar_sufficient_alt1": C.similar_sufficient_alt1,
    # task 5: siblings that never print an unnamed filler (families/fillers.py)
    "lat.shadow_alt5": F.shadow_alt5,
    "lat.isosceles_alt1": F.isosceles_alt1,
    "lat.perp_transversal_alt1": F.perp_transversal_alt1,
}

# "what is one possible value of x": every value the area range allows is keyed, as College
# Board's key for this item does ("10/3, 15/4, 25/6"): satbank.multikey, meeting 2026-12-10 task 2
TEMPLATES["lat.area_range"] = keyed_all(TEMPLATES["lat.area_range"])

TOPIC = Topic(
    slug="lines_angles_and_triangles",
    name="Lines, Angles, and Triangles",
    domain="Geometry and Trigonometry",
    templates=TEMPLATES,
    audits=AUDITS,
    sources=ALL,
    excluded=EXCLUDED,
)
