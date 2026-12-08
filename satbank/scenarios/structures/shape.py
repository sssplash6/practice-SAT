"""shape: the size of a real object or space: area, perimeter, volume or surface.

Extra:  shape   "rectangle", "rectangular prism", "circle" or "cylinder"
Roles:  rectangle          length, width                 (Qty, one unit for all)
        rectangular prism  length, width, height
        circle             radius
        cylinder           radius, height
Text:   setup   the object with its sizes: "A rectangular vegetable garden is {length} long and {width} wide."
        what    the noun phrase a question asks about: "the garden"
Derived: area (or volume) at the corners; limits["area"] / limits["volume"] if given. A prism or a rectangle
         must not be a sliver: the longest side is at most 20 times the shortest at every corner.
Templates: measure.forward, measure.inverse, context.container_percent, context.open_box, circles.* contexts.
"""
from fractions import Fraction as F

from .. import Case, Contract, Qty

NEEDS = {"rectangle": ("length", "width"), "rectangular prism": ("length", "width", "height"),
         "circle": ("radius",), "cylinder": ("radius", "height")}


def derive(case, v):
    shape = case.extra.get("shape")
    if shape not in NEEDS:
        raise ValueError(f"extra['shape'] must be one of {sorted(NEEDS)}")
    missing = [r for r in NEEDS[shape] if r not in v]
    if missing:
        raise ValueError(f"a {shape} needs roles {missing}")
    sides = [v[r] for r in NEEDS[shape]]
    if max(sides) > 20 * min(sides):
        raise ValueError("one side is more than 20 times another")
    if shape == "rectangle":
        return {"area": v["length"] * v["width"]}
    if shape == "rectangular prism":
        return {"volume": v["length"] * v["width"] * v["height"]}
    if shape == "circle":
        return {"area_over_pi": v["radius"] ** 2}
    return {"volume_over_pi": v["radius"] ** 2 * v["height"]}


CONTRACT = Contract("shape", "sh", (), ("setup", "what"), derive=derive, doc=__doc__)

CASES = [
    Case("sh.community_garden.bed", "s1", "shape", "agriculture", "a community garden", "builds a raised bed",
         roles={"length": Qty("length", "foot", 6, 16, 1, kind="length.garden"),
                "width": Qty("width", "foot", 3, 6, 1, kind="length.garden")},
         text={"setup": "A raised garden bed in a community garden is a rectangle {length} long and {width} wide.",
               "what": "the garden bed"},
         extra={"shape": "rectangle"}, model=("area_and_volume/1.1",), note="raised beds 4 to 16 feet long, 3 to 6 wide"),
    Case("sh.moving_truck.cargo", "s1", "shape", "shipping", "a moving company", "loads a box truck",
         roles={"length": Qty("length", "foot", 10, 26, 2, kind="length.object.large"),
                "width": Qty("width", "foot", 7, 8, 1, kind="length.object.large"),
                "height": Qty("height", "foot", 6, 8, 1, kind="length.object.large")},
         text={"setup": "The cargo space of a moving truck is a rectangular prism {length} long, {width} wide, "
                        "and {height} high.",
               "what": "the cargo space"},
         extra={"shape": "rectangular prism"}, model=("area_and_volume/2.4",),
         note="box trucks are 10 to 26 feet long and about 7 to 8 feet wide and high"),
    Case("sh.water_tower.tank", "s1", "shape", "civic", "a town", "stores water in a cylindrical tank",
         roles={"radius": Qty("radius", "foot", 10, 30, 1, kind="length.building.height"),
                "height": Qty("height", "foot", 20, 50, 2, kind="length.building.height")},
         text={"setup": "A town stores drinking water in a cylindrical tank with a radius of {radius} and a "
                        "height of {height}.",
               "what": "the tank"},
         extra={"shape": "cylinder"}, model=("area_and_volume/1.10",), note="ground storage tanks 20 to 60 feet across"),
]
