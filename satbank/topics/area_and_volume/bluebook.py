"""The Area and Volume items of Bluebook practice tests 4 to 11 (math wave m1, C2).

The same pattern as sources.py: each record pins a template to the printed
item's own numbers, and no answer is written here. `math_wave.py status` drives
each one and compares it with material/bluebook/transcript.json. These items
are kept apart from the official set: they never enter material/keys,
material/transcripts or sources.py.

`wrongs` names the printed wrong answers out of the template's pool, in the
order they are offered, wherever the pool models them.
"""

from __future__ import annotations

from fractions import Fraction as F

from ...shapes import UNITS
from ...topic import S, Source
from .families.measure import forward, inverse
from .families.newkinds import (cube_minus_sphere, flux_squares, glued_prisms, open_box,
                                prism_surface, removed_area, similar_solid_sum)
from .families.scaling import similar_area
from .families.special import missing_side

CM, IN, M, FT, U = UNITS

ALL: list[Source] = [
    S("t4.m2.26", lambda r: glued_prisms(r, 0, frame=0, s=8, H=90,
                                         wrongs=["half", "double", "square"]),
      "new kind; 9, the printed option C, has no derivation the explanation names"),
    S("t5.m1.15", lambda r: forward(r, 0, shape_key="cylinder", measure="volume",
                                    dims={"r": 11, "h": 6}, unit=CM, given_form="diameter",
                                    frame="has", fmt="mcq",
                                    wrongs=["lateral", "no_square", "diameter"]),
      "264π, twice the lateral area, is not modelled"),
    S("t5.m2.14", lambda r: open_box(r, 0, frame=0, dims={"e": 29}, fmt="spr"),
      "new kind"),
    S("t5.m2.22", lambda r: similar_area(r, 0, direction="area_from_ratio", shape="rectangle",
                                         k=6, area=54, fmt="mcq",
                                         wrongs=["linear", "unchanged", "cube"]),
      "the printed 9 (54/6) and 36 (6 squared) are not in the pool"),
    S("t5.m2.27", lambda r: flux_squares(r, 0, frame=0, k=3, rate=29, s=4, fmt="spr"),
      "new kind"),
    S("t6.m1.14", lambda r: forward(r, 0, shape_key="triangle", measure="area",
                                    dims={"b": 5, "h": 3}, unit=IN, frame="has", fmt="spr"),
      "the printed item gives the legs on a right-triangle figure; the engine states the "
      "base and height in the sentence"),
    S("t6.m2.16", lambda r: inverse(r, 0, shape_key="prism_base", measure="volume",
                                    unknown="h", dims={"B": 24, "h": 18}, unit=CM, fmt="mcq",
                                    wrongs=["given", "halve_measure", "subtract"]),
      "printed as a cylinder; V = Bh is the same for the engine's prism, and 10,368 "
      "(volume times base area) is not modelled"),
    S("t7.m1.2", lambda r: removed_area(r, 0, frame=0, whole=72, removed=20, fmt="mcq",
                                        wrongs=["add", "whole", "removed_only"]),
      "new kind; the printed 84 and 80 have no derivation the explanation names"),
    S("t7.m2.13", lambda r: forward(r, 0, shape_key="circle", measure="area",
                                    dims={"r": F(21, 10)}, unit=IN, frame="has", fmt="spr",
                                    ask_coefficient=True),
      "the engine prints the radius 2.1 as 21/10"),
    S("t8.m1.18", lambda r: similar_area(r, 0, direction="ratio_from_sides", k=43, fmt="mcq",
                                         wrongs=["linear", "double", "cube"]),
      "printed with circles of radii 3n and 129n; the engine asks the same squared ratio "
      "of two squares, and 129 (circle B's coefficient) is not modelled"),
    S("t8.m2.13", lambda r: forward(r, 0, shape_key="rectangle", measure="area",
                                    dims={"l": 34, "w": 29}, unit=CM, style="abbr",
                                    frame="with", fmt="spr")),
    S("t8.m2.22", lambda r: cube_minus_sphere(r, 0, frame=0, e=68,
                                              wrongs=["sphere", "no_four_thirds",
                                                      "circle_area"]),
      "new kind; the printed 164,500 is near the sphere's volume (164,636) but is not it"),
    S("t9.m1.1", lambda r: missing_side(r, 0, sides=(4, 6, 8),
                                        wrongs=["add", "given_y", "minus_one"]),
      "the printed 2 (6 - 4) and 24 (4 × 6) are not in the pool"),
    S("t9.m1.27", lambda r: similar_solid_sum(r, 0, frame=0, k=5, vx=10, sx=58, ask="sum",
                                              fmt="spr"),
      "new kind"),
    S("t10.m1.22", lambda r: similar_area(r, 0, direction="area_from_ratio",
                                          shape="rectangle", k=F(1, 10), area=600,
                                          fmt="mcq", wrongs=["linear", "unchanged", "down"]),
      "printed as a ballroom floor and its scale model; the printed 10 and 150 are not "
      "modelled"),
    S("t10.m2.4", lambda r: forward(r, 0, shape_key="rectangle", measure="perimeter",
                                    dims={"l": 4, "w": 9}, unit=IN, frame="with", fmt="mcq",
                                    wrongs=["half", "area", "double_width"]),
      "the printed 17 and 22 (one side doubled plus the other) are not in the pool"),
    S("t11.m1.26", lambda r: prism_surface(r, 0, frame=0, a=24, L=F(8, 3), h=15,
                                           wrongs=["length_four", "multiplied", "volume"]),
      "new kind; all three printed wrong answers are modelled"),
    S("t11.m2.3", lambda r: forward(r, 0, shape_key="rectangle", measure="area",
                                    dims={"l": 56, "w": 28}, unit=IN, frame="has", fmt="mcq",
                                    wrongs=["add", "perimeter", "square_sum"]),
      "the printed 28 (56 - 28) is not in the pool"),
]

EXCLUDED: dict[str, str] = {}
