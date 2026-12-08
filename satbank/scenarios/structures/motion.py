"""motion: an object launched straight up: h(t) = h0 + v0 t - g t^2 (g = 16 in feet, 4.9 in meters).

Roles:  h0  Qty   the launch height (foot or meter)
        v0  Qty   the launch speed (foot per second or meter per second, matching h0)
Text:   setup  the launch with {h0} and {v0}: "A ball is thrown straight up from a balcony {h0} above the
               ground with an initial speed of {v0}."
        what   "the ball"
Derived: the greatest height h0 + v0^2/(4g) and the time to land; the greatest height must be believable for
         the object (limits["top"]), and the flight under 60 seconds.
Templates: nlfunc.quad_feature, nlfunc.solve_quadratic, nlfunc.interpret_value (thrown objects).
NO_LANDING lists objects that are caught, tipped, burst at the top or come down on a parachute: never ask when they
land or hit the ground (draw with where=lambda c: c.id not in NO_LANDING). Reviewers W7 and T2, 2026-12-07.
"""
from fractions import Fraction as F
import math

from .. import Case, Contract, Qty

NO_LANDING = frozenset({"mo.pizzeria.dough", "mo.sidewalk.juggler", "mo.tipoff.referee",
                        "mo.safety_drill.flare", "mo.fireworks.shell"})

G = {"foot": F(16), "meter": F(49, 10)}


def derive(case, v):
    g = G[case.roles["h0"].unit]
    top = v["h0"] + v["v0"] ** 2 / (4 * g)
    land = (float(v["v0"]) + math.sqrt(float(v["v0"]) ** 2 + 4 * float(g) * float(v["h0"]))) / (2 * float(g))
    if land > 60:
        raise ValueError("a flight longer than a minute is not a thrown or launched object")
    return {"top": top}


CONTRACT = Contract("motion", "mo", ("h0", "v0"), ("setup", "what"), derive=derive, doc=__doc__)

CASES = [
    Case("mo.balcony.ball", "s1", "motion", "sport", "a student", "throws a ball from a balcony",
         roles={"h0": Qty("height", "foot", 12, 40, 2, kind="height.launch"),
                "v0": Qty("speed", "foot per second", 16, 48, 4, kind="speed.launch.fps")},
         text={"setup": "A ball is thrown straight up from a balcony {h0} above the ground with an initial "
                        "speed of {v0}.",
               "what": "the ball"},
         model=("nonlinear_functions/2.18",), limits={"top": (12, 80)}, note="a hand throw reaches 20 to 60 feet per second"),
    Case("mo.science_fair.rocket", "s1", "motion", "science", "a science club", "launches a model rocket",
         roles={"h0": Qty("height", "meter", 0, 2, 1, kind="height.launch.m"),
                "v0": Qty("speed", "meter per second", 20, 60, 5, kind="speed.launch.mps")},
         text={"setup": "A model rocket is launched straight up from a platform {h0} above the ground with an "
                        "initial speed of {v0}.",
               "what": "the rocket"},
         model=("nonlinear_functions/2.30",), limits={"top": (0, 250)}, note="small model rockets reach 50 to 300 meters"),
    Case("mo.cliff.pebble", "s1", "motion", "nature", "a hiker", "tosses a pebble up from a cliff edge",
         roles={"h0": Qty("height", "foot", 60, 200, 10, kind="height.launch"),
                "v0": Qty("speed", "foot per second", 8, 32, 4, kind="speed.launch.fps")},
         text={"setup": "A pebble is tossed straight up from the edge of a cliff {h0} above a river with an "
                        "initial speed of {v0}.",
               "what": "the pebble"},
         model=("bluebook/t7.m2.19",), limits={"top": (60, 220)}, note="a gentle toss, 8 to 32 feet per second"),
]
