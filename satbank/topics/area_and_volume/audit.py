"""Independent re-derivation of every Area and Volume answer.

Written from the geometry rather than from the generators: plain floats, no
Exact, and no formula taken from `shapes.py`. The only formulas shared are the
ones in `verify.py`, which were themselves written a second time from the
geometry. Inverse items are checked by root-finding the unknown, so the two
routes share no algebra.

A wrong answer has to be produced twice, identically, by two separately
written pieces of code, to escape.
"""

from __future__ import annotations

import math

from ...audit import AuditError, close, sig3, solve_for
from ...verify import NUMERIC, ORDER


def _measure(shape: str, measure: str, dims: dict) -> float:
    return NUMERIC[(shape, measure)](*[dims[k] for k in ORDER[shape]])


def measure_forward(p: dict):
    v = _measure(p["shape"], p["measure"], p["dims"])
    if p.get("ask_coefficient"):
        v /= math.pi
    near = p.get("approximate")
    if near:
        # True is three significant figures; a number is the unit the source
        # rounds every option to -- 3.14 rounds to the nearest hundred
        v = sig3(v) if near is True else round(v / near) * near
    return v


def measure_inverse(p: dict):
    shape, measure, unknown, dims = p["shape"], p["measure"], p["unknown"], p["dims"]
    total = _measure(shape, measure, dims)
    found = solve_for(lambda x: _measure(shape, measure, {**dims, unknown: x}), total)
    if not close(found, dims[unknown], 1e-6):
        raise AuditError(f"inverse does not invert: solved {found}, built {dims[unknown]}")
    if p.get("then_measure"):
        return _measure(shape, p["then_measure"], dims)
    return dims[unknown]


def similar_linear(p: dict):
    return p["scaled"] * p["k"]


def similar_area(p: dict):
    m = p["mode"]
    if m == "area_from_ratio":
        return p["base"] * p["k"] ** 2
    if m == "ratio_from_sides":
        return p["k"] ** 2
    return p["big_side"] / p["k"]


def solid_scaling(p: dict):
    if p["mode"] == "volume_multiple":
        return p["v"] * p["rf"] ** 2 * p["hf"]
    if p["a"] ** 2 * p["b"] != p["mult"]:
        raise AuditError(f"{p['a']}^2 x {p['b']} != {p['mult']}")
    return f"R = {p['a']}r and H = {p['b']}h"


def percent_change(p: dict):
    return p["area"] * p["ratio"] ** 2


def circle_3pt(p: dict):
    r = p["r"]
    return 2.0 * r if p["ask"] == "circumference" else r * r


def triangle_area(p: dict):
    (x1, y1), (x2, y2), (x3, y3) = p["pts"]
    return abs(x1 * (y2 - y3) + x2 * (y3 - y1) + x3 * (y1 - y2)) / 2.0


def square_diagonals(p: dict):
    da, db = 2.0 * p["a"], 2.0 * p.get("b", p["a"])
    ask = p.get("ask", "area")
    if ask == "area":
        return da * db / 2.0
    side = math.hypot(p["a"], p.get("b", p["a"]))
    return side if ask == "side" else 4.0 * side


def leg_from_area(p: dict):
    drawn = math.hypot(p["dx"], p["dy"])
    if not close(0.5 * drawn * p["other"], p["area"], 1e-9):
        raise AuditError("stated area disagrees with the two legs")
    return 2.0 * p["area"] / drawn


def expression_measure(p: dict):
    if p["shape"] == "square":
        s = p["s"]
        return f"{s} * {s}" if p["measure"] == "area" else f"4 * {s}"
    l, w = p["l"], p["w"]
    return f"{l} * {w}" if p["measure"] == "area" else f"2({l} + {w})"


def symbolic_volume(p: dict):
    c, rel, solid = p["c"], p["relation"], p.get("solid", "cylinder")
    if solid == "cylinder":
        return {"longer": f"V = pi*r^3 + {c}pi*r^2",
                "times": f"V = {c}pi*r^3",
                "shorter": f"V = 2pi*r^3 - {c}pi*r^2",
                "twice_plus": f"V = 2pi*r^3 + {c}pi*r^2"}[rel]
    return {"longer": f"V = s^3 + {c}s^2",
            "times": f"V = {c}s^3",
            "shorter": f"V = 2s^3 - {c}s^2",
            "twice_plus": f"V = 2s^3 + {c}s^2"}[rel]


def remaining_volume(p: dict):
    return p["base"] * p["h"] - p["filled"]


def combined_area(p: dict):
    return p["tri"] + p["s"] ** 2


def missing_side(p: dict):
    x, y, z = p["x"], p["y"], p["z"]
    if x + y + z != p["perimeter"]:
        raise AuditError("sides do not sum to the stated perimeter")
    if not (x + y > z and x + z > y and y + z > x):
        raise AuditError(f"({x}, {y}, {z}) violates the triangle inequality")
    return float(p["perimeter"] - x - y)


def container_percent(p: dict):
    f = (100.0 + p["pct"] if p.get("up", True) else 100.0 - p["pct"]) / 100.0
    dim = p.get("dim", "radius")
    rb = p["rA"] * (f if dim in ("radius", "both") else 1.0)
    hb = p["h"] * (f if dim in ("height", "both") else 1.0)
    vb = math.pi * rb * rb * hb
    if p.get("ask", "volume") == "volume":
        return vb
    return vb / (math.pi * p["rA"] ** 2 * p["h"])


def equal_area_square(p: dict):
    side = math.sqrt(math.pi * p["r"] ** 2)
    return side if p.get("ask", "side") == "side" else 4.0 * side


def circle_convert(p: dict):
    r = p["r"]
    return {"radius": r, "diameter": 2 * r, "circumference": math.tau * r,
            "area": math.pi * r * r}[p["ask"]]


def formula_solve(p: dict):
    return round((p["b"] * p["volume"] / (p["a"] * math.pi)) ** (1 / 3), 2)


# ------------------------------------------- math wave m1: Bluebook new kinds

def removed_area(p: dict):
    return float(p["whole"] - p["removed"])


def open_box(p: dict):
    l, w, h = p["l"], p["w"], p["h"]
    return float(l * w + 2 * h * (l + w))       # the bottom and four sides, no lid


def flux_squares(p: dict):
    k, rate = p["k"], p["rate"]
    area = p["total"] / rate                    # both squares together
    small = area / (1 + k * k)
    return rate * k * k * small


def glued_prisms(p: dict):
    n, d = p["ratio"]
    H = p["H"]
    # (2K - 2s^2)/K = n/d  <=>  2s^2/K = 2 - n/d, and 2s^2/K rises with s
    found = solve_for(lambda x: 2 * x * x / (2 * x * x + 4 * x * H), 2 - n / d)
    if not close(found, p["s"], 1e-6):
        raise AuditError(f"the ratio gives a side of {found}, the item was built on {p['s']}")
    return found


def cube_minus_sphere(p: dict):
    e = p["e"]
    if p["r"] * 2 != e:
        raise AuditError("the sphere does not touch every face of the cube")
    return float(round(e ** 3 - 4.0 / 3.0 * math.pi * (e / 2.0) ** 3))


def similar_solid_sum(p: dict):
    k = math.sqrt(p["sy"] / p["sx"])
    vx = p["vy"] / k ** 3
    return vx + p["vy"] if p["ask"] == "sum" else vx


def prism_surface(p: dict):
    a, (n, d), h = p["a"], p["L"], p["h"]
    L = n / d
    width = a / L                                # coefficient of t
    t_coef = 2 * a + 2 * width * h               # two bases and the two width faces
    const = 2 * L * h                            # the two length faces
    t_coef, const = round(t_coef), round(const)
    return f"{t_coef:,}t + {const:,}" if const else f"{t_coef:,}t"


# ------------------------------------------------ math wave m2: new templates

def flux_squares_alt1(p: dict):
    k, rate, ask = p["k"], p["rate"], p["ask"]
    area = p["total"] / rate                    # both squares together
    smaller = area / (1 + k * k)                # areas are k^2 : 1
    return rate * smaller * (k * k if ask == "larger" else 1)


def similar_solid_sum_alt1(p: dict):
    k = math.sqrt(p["sy"] / p["sx"])            # length ratio from the area ratio
    if p["ask"] == "large":
        vx = p["given"]
        vy = vx * k ** 3
        return vy
    vy = p["given"]
    vx = vy / k ** 3
    return vx + vy if p["ask"] == "sum" else vx


def cylinder_volume_med1(p: dict):
    r = p["d"] / 2.0
    return math.pi * r * r * p["h"]


def cylinder_inverse_med1(p: dict):
    K = p["K"]                                   # the volume is K pi
    if p["ask"] == "r":
        h = p["h"]
        return solve_for(lambda x: x * x * h, K)
    r = p["r"]
    return solve_for(lambda x: r * r * x, K)


def square_chain_med2(p: dict):
    g = p["given"]
    if p["mode"] == "sq_p2a":
        side = g / 4.0
        return side * side
    if p["mode"] == "sq_a2p":
        return 4.0 * math.sqrt(g)
    l = p["l"]
    w = solve_for(lambda x: l * x, g)
    return 2.0 * (l + w)


def container_percent_med1(p: dict):
    f = 1.0 + (p["pct"] if p["up"] else -p["pct"]) / 100.0
    r, h = p["r"], p["h"]
    if p["dim"] == "radius":
        r *= f
    else:
        h *= f
    return math.pi * r * r * h


def tri_prism_volume(p: dict):
    B, H, c, L = p["B"], p["H"], p["c"], p["L"]
    half = B / 2.0 if p["shape"] == "iso" else B
    if not close(half * half + H * H, c * c, 1e-12):
        raise AuditError("the slanted side does not fit the base and height")
    return 0.5 * B * H * L


def circle_area_med1(p: dict):
    return math.pi * p["r"] ** 2


def similar_linear_med1(p: dict):
    return p["x"] * p["b1"] / p["a1"]


def relational_rect_easy4(p: dict):
    w, d = p["w"], p["d"]
    length = w + d if p["rel"] == "plus" else w * d
    return float(length * w)


def similar_linear_easy2(p: dict):
    if p["p2"] != p["p1"] * p["k"]:
        raise AuditError("the table's perimeters are not in the stated ratio")
    return p["scaled"] * p["p2"] / p["p1"]


def prism_edge_easy2(p: dict):
    a, b = p["a"], p["b"]
    return solve_for(lambda x: a * b * x, p["V"])


def prism_volume_expr(p: dict):
    return f"{p['l']}*{p['w']}*{p['h']}"


AUDITS = {
    "measure_forward": measure_forward,
    "measure_inverse": measure_inverse,
    "similar_linear": similar_linear,
    "similar_area": similar_area,
    "solid_scaling": solid_scaling,
    "percent_change": percent_change,
    "circle_3pt": circle_3pt,
    "triangle_area": triangle_area,
    "square_diagonals": square_diagonals,
    "leg_from_area": leg_from_area,
    "expression_measure": expression_measure,
    "symbolic_volume": symbolic_volume,
    "remaining_volume": remaining_volume,
    "combined_area": combined_area,
    "missing_side": missing_side,
    "container_percent": container_percent,
    "equal_area_square": equal_area_square,
    "circle_convert": circle_convert,
    "formula_solve": formula_solve,
    # math wave m1: each new template has its own kind; where its params mean
    # the same mathematics as an original's, the original's solver re-derives it
    "combined_area_alt1": combined_area,
    "missing_side_alt1": missing_side,
    "expression_measure_alt1": expression_measure,
    "circle_convert_alt1": circle_convert,
    "remaining_volume_alt1": remaining_volume,
    "container_percent_alt1": container_percent,
    "symbolic_volume_alt1": symbolic_volume,
    "solid_scaling_alt1": solid_scaling,
    "forward_easy1": measure_forward,
    "forward_easy2": measure_forward,
    "forward_easy3": measure_forward,
    "inverse_easy1": measure_inverse,
    "circle_convert_easy1": circle_convert,
    "removed_area": removed_area,
    "open_box": open_box,
    "flux_squares": flux_squares,
    "glued_prisms": glued_prisms,
    "cube_minus_sphere": cube_minus_sphere,
    "similar_solid_sum": similar_solid_sum,
    "prism_surface": prism_surface,
    # math wave m2
    "flux_squares_alt1": flux_squares_alt1,
    "glued_prisms_alt1": glued_prisms,
    "prism_surface_alt1": prism_surface,
    "similar_solid_sum_alt1": similar_solid_sum_alt1,
    "cylinder_volume_med1": cylinder_volume_med1,
    "cylinder_inverse_med1": cylinder_inverse_med1,
    "square_chain_med2": square_chain_med2,
    "container_percent_med1": container_percent_med1,
    "similar_area_alt1": similar_area,
    "open_box_alt1": open_box,
    "tri_prism_volume": tri_prism_volume,
    "circle_area_med1": circle_area_med1,
    "similar_linear_med1": similar_linear_med1,
    "relational_rect_easy4": relational_rect_easy4,
    "similar_linear_easy1": similar_linear,
    "similar_linear_easy2": similar_linear_easy2,
    "prism_edge_easy2": prism_edge_easy2,
    "equal_area_square_med1": equal_area_square,
    "prism_volume_expr": prism_volume_expr,
    # meeting 2026-12-07 task 5: corrected siblings, same mathematics as their parents
    "removed_area_alt1": removed_area,
    "open_box_alt2": open_box,
    "flux_squares_alt2": flux_squares,
    "glued_prisms_alt2": glued_prisms,
    "cube_minus_sphere_alt1": cube_minus_sphere,
    "combined_area_alt2": combined_area,
    "combined_area_alt3": combined_area,
    "circle_convert_alt2": circle_convert,
    "equal_area_square_alt1": equal_area_square,
    "leg_from_area_alt1": leg_from_area,
    "forward_easy1_alt1": measure_forward,
    "inverse_easy1_alt1": measure_inverse,
    "similar_linear_alt1": similar_linear,
    "similar_area_alt2": similar_area,
    # meeting 2026-12-07 task 3 group T8: a scenario sibling, the parent's mathematics
    "container_percent_alt2": container_percent,
    "symbolic_volume_alt2": symbolic_volume,
    "measure_forward_alt1": measure_forward,
    # task 3 wave 3 (W3g): scenario sibling, the parent's mathematics
    "equal_area_square_alt2": equal_area_square,
}
