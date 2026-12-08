"""triangle: a right triangle in a real setting (a ladder against a wall, a ramp, a kite string, a shadow).

Roles:  a, b   Qty   the two legs (one unit): a is the vertical one where there is one
Text:   setup  the setting with {a} and {b}: "The top of a ladder rests against a wall {a} above the ground,
               and the foot of the ladder is {b} from the wall."
        what   "the ladder"
Derived: the hypotenuse and the angle at the base, which must be between 1 and 85 degrees at every corner (a
         ramp steeper than its use allows, or a ladder lying flat, fails); limits["angle"] narrows it.
Templates: rtt.* contexts (sine_ratio_grid_alt*, missing_leg_grid_alt*, hypotenuse_grid_alt*), lat.shadow.
"""
import math

from .. import Case, Contract, Qty


def derive(case, v):
    angle = math.degrees(math.atan2(float(v["a"]), float(v["b"])))
    if not 1 <= angle <= 85:
        raise ValueError(f"base angle {angle:.0f} degrees")
    return {"angle": angle, "hyp": math.hypot(float(v["a"]), float(v["b"]))}


CONTRACT = Contract("triangle", "tr", ("a", "b"), ("setup", "what"), derive=derive, doc=__doc__)

CASES = [
    Case("tr.house.ladder", "s1", "triangle", "home", "a painter", "leans a ladder against a house",
         roles={"a": Qty("height on the wall", "foot", 16, 24, 1, kind="length.ladder"),
                "b": Qty("distance from the wall", "foot", 3, 6, 1, kind="length.outdoor.distance")},
         text={"setup": "A painter leans a ladder against a house so that its top touches the wall {a} above the "
                        "ground and its foot is {b} from the wall.",
               "what": "the ladder"},
         model=("lines_angles_and_triangles/1.5",), limits={"angle": (65, 83)},
         note="safe ladder angle about 75 degrees (1 out for every 4 up)"),
    Case("tr.library.ramp", "s1", "triangle", "build", "a library", "builds a wheelchair ramp",
         roles={"a": Qty("rise", "inch", 12, 24, 2, kind="length.object.small"),
                "b": Qty("run", "inch", 288, 360, 12, kind="length.object.large")},
         text={"setup": "A wheelchair ramp at a library rises {a} over a horizontal distance of {b}.",
               "what": "the ramp"},
         model=("lines_angles_and_triangles/2.2",), limits={"angle": (1, 5)},
         note="code allows at most 1 inch of rise per 12 inches of run (about 4.8 degrees)"),
    Case("tr.beach.kite", "s1", "triangle", "leisure", "a child", "flies a kite on a beach",
         roles={"a": Qty("height of the kite", "foot", 30, 90, 3, kind="length.building.height"),
                "b": Qty("distance along the ground", "foot", 20, 80, 4, kind="length.outdoor.distance")},
         text={"setup": "A kite on a beach flies {a} above the ground, directly above a point {b} from where its "
                        "string is held at ground level.",
               "what": "the kite string"},
         model=("lines_angles_and_triangles/1.5",), note="kite strings are 50 to 150 feet long"),
]
