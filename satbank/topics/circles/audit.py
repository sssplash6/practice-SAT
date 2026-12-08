"""Independent re-derivation of every Circles answer.

Written from the geometry and the algebra, not from the generators: plain
floats and plain Fractions, no Exact, and nothing imported from the templates
except the two functions that decide how a point or an equation is spelled,
which are not mathematics. Where a template ran a formula forwards, this runs
it from the printed numbers instead -- the centre and radius are recovered by
completing the square from the coefficients the item actually prints, not from
the h, k and r the template started with, so a template that prints an
equation it did not mean cannot pass.
"""

from __future__ import annotations

import math
from fractions import Fraction as F

from ...audit import AuditError
from .render import MINUS, point, standard_equation

TAU = 2.0 * math.pi


def supply_radius(p: dict) -> float:
    return p["pi_coefficient"] / 2.0


def supply_diameter(p: dict) -> float:
    return 2.0 * math.sqrt(p["area_pi_coefficient"])


# ------------------------------------------------------------------- arcs

def arc(p: dict) -> float:
    theta = p["theta"]
    if p["mode"] == "arc":
        return p["circumference"] * theta / 360.0
    return p["length"] * 360.0 / theta


def arc_pair(p: dict) -> float:
    if p["mode"] == "sum":
        return p["minor"] + p["major"]
    whole = p["given"] * 360.0 / p["theta"]
    return whole - p["given"]


def arc_fraction(p: dict) -> float:
    share = p["length"] / (TAU * p["r"])
    if abs(share - p["num"] / p["den"]) > 1e-9:
        raise AuditError(f"the printed arc is {share} of the circle, not "
                         f"{p['num']}/{p['den']}")
    return share


def arc_angle(p: dict) -> float:
    return 360.0 - p["theta"] if p["ask"] == "major" else float(p["theta"])


def chord_angle(p: dict) -> float:
    # two radii and the chord make an isosceles triangle: the angles sum to 180
    central = 180.0 - 2.0 * p["base"]
    if p["ask"] == "central":
        return central
    return TAU * p["r"] * central / 360.0


def sector(p: dict) -> float:
    whole = math.pi * p["r"] ** 2
    if p["ask"] == "area":
        return whole * p["theta"] / 360.0
    return 360.0 * p["area"] / whole


# ----------------------------------------------------------------- angles

def degree_radian(p: dict) -> float:
    if p["mode"] == "to_radians":
        turns = p["deg"] / 180.0
        return turns if p["ask"] == "coefficient" else turns * math.pi
    return 180.0 * p["num"] / p["den"]


def unit_circle_angle(p: dict) -> float:
    left = 180.0 - p["a"] - p["b"]
    return left * math.pi / 180.0 if p["ask"] == "radians" else left


def coterminal(p: dict) -> float:
    # the two named points are opposite ends of a diameter, so the angle is a
    # half turn, and any whole number of full turns may be added to it
    return (1.0 + 2.0 * p["k"]) * math.pi


def exact_trig(p: dict) -> float:
    a = p["num"] * math.pi / p["den"]
    return math.cos(a) if p["fn"] == "cos" else math.sin(a)


# --------------------------------------------------------------- equations

def _complete(p: dict) -> tuple[F, F, F]:
    """Centre and squared radius, from the coefficients the item prints.

    a(x^2 + y^2) + dx + ey = c  ->  (x + d/2a)^2 + (y + e/2a)^2 = c/a + h^2 + k^2
    """
    a, d, e, c = F(p["lead"]), F(p["d"]), F(p["e"]), F(p["rhs"])
    if a == 0:
        raise AuditError("an equation with no squared terms is not a circle")
    h, k = -d / (2 * a), -e / (2 * a)
    r2 = c / a + h * h + k * k
    if r2 <= 0:
        raise AuditError(f"radius squared came out as {r2}, so this is not a circle")
    return h, k, r2


def equation_read(p: dict):
    h, k, r2 = _complete(p)
    if p.get("symbolic"):
        n = math.sqrt(float(r2))
        if abs(n - round(n)) > 1e-9:
            raise AuditError(f"the radius coefficient {n} is not a whole number")
        return float(round(n))
    if p["ask"] == "center":
        return point(h, k)
    root = math.sqrt(float(r2))
    return root if p["ask"] == "radius" else 2.0 * root


def equation_write(p: dict):
    h, k = F(*p["h"]), F(*p["k"])
    if p["ask"] == "equation":
        if p.get("sym"):
            rhs = f"{p['mult'] ** 2}{p['sym']}²"
        else:
            rhs = str(F(*p["r2"]))
        return standard_equation(h, k, rhs)
    r2 = F(*p["r2"])
    value = {"a": -2 * h, "b": -2 * k, "c": h * h + k * k - r2}[p["coef"]]
    return float(value)


def point_on(p: dict):
    h, k, r = p["h"], p["k"], p["r"]
    if p["mode"] == "coordinate":
        # the named point sits at the far edge along one axis, so the other
        # coordinate is forced: solve (x - h)^2 + (y - k)^2 = r^2 with one known
        off = p["side"] * r
        rest = r * r - off * off
        if rest != 0:
            raise AuditError("the stated point does not pin the coordinate down")
        return float(k if p["axis"] == "x" else h)
    dx, dy = p["dx"], p["dy"]
    if dx * dx + dy * dy != r * r:
        raise AuditError("the named point is not on the circle")
    return point(2 * h - (h + dx), 2 * k - (k + dy))


def interior(p: dict):
    r2 = p["r"] ** 2
    ox, oy = p["out"]
    if ox * ox + oy * oy <= r2:
        raise AuditError("the keyed point is not outside the circle")
    for name in ("far", "sq"):
        ax, ay = p[name]
        if ax * ax + ay * ay >= r2:
            raise AuditError(f"the {name} point is not inside the circle")
    return point(p["h"] + ox, p["k"] + oy)


def equation_read_easy(p: dict) -> float:
    # the printed right side is r squared; the center plays no part
    if p["r2"] <= 0:
        raise AuditError("a circle needs a positive right side")
    return math.sqrt(p["r2"])


def tangent(p: dict) -> float:
    dx, dy = p["dx"], p["dy"]
    if dy == 0:
        raise AuditError("a tangent at that point is vertical")
    return -dx / dy


def transform(p: dict):
    if p["mode"] == "scale":
        return float(p["scale"] ** 2 * p["r2"])
    step = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}[p["dir"]]
    if p["ask"] == "rhs":
        return float(p.get("times", 1) * p["r2"])
    h = p["h"] + step[0] * p["shift"]
    k = p["k"] + step[1] * p["shift"]
    return standard_equation(F(h), F(k), str(p["r2"]))


def circumference_easy(p: dict) -> float:
    r = p["size"] if p["given"] == "radius" else p["size"] / 2.0
    return TAU * r


# ------------------------------------------- Bluebook new kinds (math wave m1)

def exact_tan(p: dict) -> float:
    return math.tan(p["num"] * math.pi / p["den"])


def point_range(p: dict) -> float:
    # a point on the circle is at most r from the center along each axis
    c = p["h"] if p["axis"] == "a" else p["k"]
    if not c - p["r"] <= p["value"] <= c + p["r"]:
        raise AuditError("the keyed coordinate is not reached by any point of the circle")
    return float(p["value"])


def inscribed_rectangle(p: dict) -> float:
    # sides s and s*sqrt(3): the area is s^2*sqrt(3) and the diagonal 2s
    s = math.sqrt(p["area_coef"])
    return 2.0 * s if p["ask"] == "diameter" else s


def inscribed_square(p: dict) -> float:
    return 2.0 * p["radius"] / math.sqrt(2.0)


def tangent_point(p: dict):
    # X is on the tangent at P exactly when PX is perpendicular to CP
    cx, cy, px, py = p["h"], p["k"], p["px"], p["py"]
    hits = [(F(x), F(y)) for x, y in p["points"]
            if (F(x) - px) * (px - cx) + (F(y) - py) * (py - cy) == 0
            and (F(x), F(y)) != (px, py)]
    if len(hits) != 1:
        raise AuditError(f"{len(hits)} of the offered points lie on the tangent")
    return point(*hits[0])


def shift_and_scale(p: dict):
    dx, dy = {"right": (1, 0), "left": (-1, 0), "up": (0, 1), "down": (0, -1)}[p["dir"]]
    h, k = p["h"] + dx * p["shift"], p["k"] + dy * p["shift"]
    return standard_equation(F(h), F(k), f"({p['scale'] ** 2})({p['r2']})")


def right_chord(p: dict) -> float:
    r2 = p["p"] ** 2 + p["q"]          # the distance formula from the center to A
    return math.sqrt(2.0 * r2)          # the hypotenuse of a right isosceles triangle


def center_radius(p: dict) -> str:
    c = str(p["h"]).replace("-", MINUS)
    centre = f"({c}, {p['sym']})" if p["which"] == "y" else f"({p['sym']}, {c})"
    return f"The center is at {centre} and the radius is {p['r']}."


def radii_triangle(p: dict) -> float:
    if p["mode"] == "perimeter":
        return float(p["perimeter"] - 2 * p["r"])
    return (180.0 - p["central"]) / 2.0


def radian_sum(p: dict) -> float:
    a, b = F(*p["first"]), F(*p["extra"])
    total = a + b if p["sense"] == "greater" else a - b
    return float(total) * 180.0


def diameters_arcs(p: dict) -> float:
    half = p["whole"] * math.pi / 2.0
    small = half / (p["ratio"] + 1)
    return half - small if p["ask"] == "far" else small


def axis_tangent(p: dict):
    i = 0 if p["axis"] == "y" else 1        # distance to the y-axis is |x|
    hits = [c for c in p["centers"] if abs(c[i]) == p["r"]]
    if len(hits) != 1:
        raise AuditError(f"{len(hits)} of the offered circles touch the axis once")
    return standard_equation(F(hits[0][0]), F(hits[0][1]), str(p["r"] ** 2))


def diameter_endpoints(p: dict) -> float:
    x1, y1, x2, y2 = p["ends"]
    return math.hypot(x2 - x1, y2 - y1) / 2.0


# ------------------------------------------ difficulty depth (math wave m2)

def arc_hard1(p: dict) -> float:
    circumference = p["length"] * 360.0 / p["theta"]
    r = circumference / TAU
    return math.pi * r * r if p["ask"] == "area" else r


def arc_pair_hard1(p: dict) -> float:
    minor_angle = math.pi * p["num"] / p["den"]
    given_angle = minor_angle if p["ask"] == "major" else TAU - minor_angle
    circumference = p["given"] * TAU / given_angle
    return circumference - p["given"]


def diameters_arcs_hard1(p: dict) -> float:
    # vertical angles: the far arc equals the long arc of the ratio, the near
    # arc the short one; short + long is a half circle
    m = p["ratio"]
    short = p["given"] / m if p["which"] == "far" else p["given"]
    circumference = 2.0 * (short + m * short)
    return circumference if p["ask"] == "circumference" else circumference / TAU


def inscribed_square_hard1(p: dict) -> float:
    if p["ask"] == "square":
        r2 = p["given"]                      # the circle's area is r^2 pi
        diagonal = 2.0 * math.sqrt(r2)
        side = diagonal / math.sqrt(2.0)
        return side * side
    side = math.sqrt(p["given"])
    r = side * math.sqrt(2.0) / 2.0
    return math.pi * r * r


def axis_tangent_hard1(p: dict) -> float:
    # x^2 + d x + y^2 + e y = c: center (-d/2, -e/2) and r^2 = c + d^2/4 + e^2/4
    h, k = -p["d"] / 2.0, -p["e"] / 2.0
    r = abs(k) if p["axis"] == "x" else abs(h)
    return r * r - h * h - k * k


def diameter_endpoints_hard1(p: dict) -> float:
    x1, y1, x2, y2 = p["ends"]
    h, k = (x1 + x2) / 2.0, (y1 + y2) / 2.0
    r2 = ((x2 - x1) ** 2 + (y2 - y1) ** 2) / 4.0
    # (x - h)^2 + (y - k)^2 - r^2 = x^2 + y^2 - 2h x - 2k y + (h^2 + k^2 - r^2)
    return {"a": -2.0 * h, "b": -2.0 * k, "c": h * h + k * k - r2}[p["coef"]]


def diameter_endpoints_easy1(p: dict) -> str:
    x1, y1, x2, y2 = p["ends"]
    return point(F(x1 + x2, 2), F(y1 + y2, 2))


def point_on_easy1(p: dict) -> str:
    hits = [c for c in p["points"]
            if (c[0] - p["h"]) ** 2 + (c[1] - p["k"]) ** 2 == p["r2"]]
    if len(hits) != 1:
        raise AuditError(f"{len(hits)} of the offered points lie on the circle")
    return point(*hits[0])


AUDITS = {
    "circles_supply_radius": supply_radius,
    "circles_supply_diameter": supply_diameter,
    "circles_arc": arc,
    "circles_arc_pair": arc_pair,
    "circles_arc_fraction": arc_fraction,
    "circles_arc_angle": arc_angle,
    "circles_chord_angle": chord_angle,
    "circles_sector": sector,
    "circles_degree_radian": degree_radian,
    "circles_unit_circle_angle": unit_circle_angle,
    "circles_coterminal": coterminal,
    "circles_exact_trig": exact_trig,
    "circles_equation_read": equation_read,
    "circles_equation_write": equation_write,
    "circles_point_on": point_on,
    "circles_interior": interior,
    "circles_tangent": tangent,
    "circles_transform": transform,
    # math wave m1: the same mathematics in a situation, and the easy tier
    "circles_supply_radius_alt1": supply_radius,
    "circles_supply_radius_alt2": supply_radius,
    # task 3 wave 2 scenario sibling (families/scenario_w2.py): the parent's mathematics
    "circles_supply_radius_alt3": supply_radius,
    "circles_supply_diameter_alt1": supply_diameter,
    "circles_supply_diameter_alt2": supply_diameter,
    "circles_sector_alt1": sector,
    "circles_arc_easy1": arc,
    "circles_equation_read_easy1": equation_read_easy,
    "circles_circumference_easy1": circumference_easy,
    "circles_exact_tan": exact_tan,
    "circles_point_range": point_range,
    "circles_inscribed_rectangle": inscribed_rectangle,
    "circles_inscribed_square": inscribed_square,
    "circles_tangent_point": tangent_point,
    "circles_shift_and_scale": shift_and_scale,
    "circles_right_chord": right_chord,
    "circles_center_radius": center_radius,
    "circles_radii_triangle": radii_triangle,
    "circles_radian_sum": radian_sum,
    "circles_diameters_arcs": diameters_arcs,
    "circles_axis_tangent": axis_tangent,
    "circles_diameter_endpoints": diameter_endpoints,
    # math wave m2: difficulty depth
    "circles_arc_hard1": arc_hard1,
    "circles_arc_pair_hard1": arc_pair_hard1,
    "circles_diameters_arcs_hard1": diameters_arcs_hard1,
    "circles_inscribed_square_hard1": inscribed_square_hard1,
    "circles_axis_tangent_hard1": axis_tangent_hard1,
    "circles_diameter_endpoints_hard1": diameter_endpoints_hard1,
    "circles_diameter_endpoints_easy1": diameter_endpoints_easy1,
    "circles_point_on_easy1": point_on_easy1,
    # meeting 2026-12-07 task 5: corrected siblings, same mathematics as the parent
    "circles_arc_fraction_alt1": arc_fraction,
    "circles_arc_hard1_alt1": arc_hard1,
    "circles_diameter_endpoints_alt1": diameter_endpoints,
    "circles_diameters_arcs_alt1": diameters_arcs,
    "circles_radian_sum_alt1": radian_sum,
    "circles_right_chord_alt1": right_chord,
    "circles_sector_alt2": sector,
    "circles_sector_alt3": sector,
}
