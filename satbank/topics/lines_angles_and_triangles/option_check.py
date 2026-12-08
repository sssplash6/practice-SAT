"""Read the printed page back, and check only one of the four options is right.

`satbank check` asks whether the key is correct. It never asks whether a
*distractor* is also correct, because nothing in the engine reads the wrong
options as mathematics -- they are strings that `assemble` sorted. An item with
two right answers therefore passes every gate the engine has. Worse, in this
topic, nothing in the engine reads the *figure* either: a triangle drawn with
the 40 degree angle at the wrong vertex is a wrong question that every one of
the seven checks calls right.

This script closes both holes for the thirty-one Lines, Angles and Triangles
templates. It parses the printed stem, the printed options and the SVG's own
pixel geometry, and from those alone it

  * measures every angle the figure marks, with what amounts to a protractor,
    and checks it against the number printed beside it, against any value the
    stem assigns to that letter, and against the item's own answer;
  * recovers every named point, so an angle the stem asks for by name --
    "the measure of angle QPR" -- is measured where the drawing actually puts
    Q, P and R rather than where the template meant to put them;
  * decides every option from its printed text and asserts that exactly one of
    them is correct and that it is the keyed one.

It imports no template, no figure builder and no solver. `generate` is used
only to obtain the finished item, exactly as a student would receive it.

    PYTHONPATH=. python3 satbank/topics/lines_angles_and_triangles/option_check.py
    PYTHONPATH=. python3 .../option_check.py --draws 400 --template lat.transversal
    PYTHONPATH=. python3 .../option_check.py --selftest

Exits non-zero on the first kind of defect it finds, and prints the item.
"""

from __future__ import annotations

import argparse
import math
import random
import re
import sys
from dataclasses import dataclass, replace
from fractions import Fraction as Q

from satbank.item import ItemError
from satbank.registry import generate
from satbank.topic import load_topics

SLUG = "lines_angles_and_triangles"
DEG = "\N{DEGREE SIGN}"
MINUS = "\N{MINUS SIGN}"
ANG = "\N{ANGLE}"
TOL = 0.4          # degrees: the slack a figure rounded to a tenth of a pixel needs


class Unreadable(Exception):
    """The printed text or the drawn figure is not something this reads."""


class Bad(Exception):
    """A defect in the item itself."""


# ===================================================== printed text -> numbers

def value(text: str):
    """The number an option carries, or None when it is not one.

    Handles the four surface forms this topic prints: a bare integer, a
    decimal, a fraction, and any of those with a degree sign. It also
    evaluates the two unevaluated forms one source item prints, "(26 . 57)" and
    "(26 + 57)", because an option a student can evaluate is an option this
    check must evaluate.
    """
    t = str(text).strip().replace(MINUS, "-").replace(",", "").replace(DEG, "")
    t = t.strip()
    m = re.fullmatch(r"\((\d+)\s*[·*x]\s*(\d+)\)", t)
    if m:
        return float(m.group(1)) * float(m.group(2))
    m = re.fullmatch(r"\((\d+)\s*\+\s*(\d+)\)", t)
    if m:
        return float(m.group(1)) + float(m.group(2))
    m = re.fullmatch(r"(-?\d+)\s*/\s*(\d+)", t)
    if m:
        return float(m.group(1)) / float(m.group(2))
    try:
        return float(t)
    except ValueError:
        return None


def numbers(text: str) -> list[float]:
    return [float(v.replace(",", ""))
            for v in re.findall(r"\d[\d,]*\.?\d*", str(text))]


def degrees_in(text: str) -> list[float]:
    return [float(v.replace(",", ""))
            for v in re.findall(r"(\d[\d,]*(?:\.\d+)?)\s*" + DEG, str(text))]


def options(item) -> list[str]:
    if item.fmt != "mcq":
        raise Unreadable("a grid-in has no options")
    return list(item.choices)


def keyed(item) -> str:
    return item.choices["ABCD".index(item.answer)]


# ================================================ a drawn figure -> geometry

LINE = re.compile(r'<line class="fg" x1="([-\d.]+)" y1="([-\d.]+)" '
                  r'x2="([-\d.]+)" y2="([-\d.]+)"/>')
ARC = re.compile(r'<path class="ar" d="M([-\d.]+),([-\d.]+) '
                 r'A([-\d.]+),[-\d.]+ 0 \d \d ([-\d.]+),([-\d.]+)"/>')
SQUARE = re.compile(r'<path class="ar" d="M([-\d.]+),([-\d.]+) L([-\d.]+),([-\d.]+) '
                    r'L([-\d.]+),([-\d.]+)"/>')
TEXT = re.compile(r'<text class="(it|lb)" x="([-\d.]+)" y="([-\d.]+)" '
                  r'text-anchor="\w+">([^<]*)</text>')
NOTE = "Note: Figure not drawn to scale."


def _dist(a, b) -> float:
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _dir(a, b) -> float:
    """Direction from a to b, in degrees, with y measured upwards."""
    return math.degrees(math.atan2(a[1] - b[1], b[0] - a[0])) % 360.0


def _between(v, a, b) -> float:
    d = abs((_dir(v, a) - _dir(v, b) + 180.0) % 360.0 - 180.0)
    return d


@dataclass
class Mark:
    vertex: tuple
    span: float
    d1: float
    d2: float
    radius: float
    label: str | None = None


class Drawn:
    """What a reader with a ruler and a protractor gets out of one figure.

    Every position is recovered from the SVG's own numbers -- the drawn
    segments, the drawn arcs, the drawn text -- and nothing is taken from the
    item's parameters, so a figure that disagrees with its stem is visible here
    and nowhere else in the engine.
    """

    def __init__(self, svg: str):
        if not svg:
            raise Unreadable("this item carries no figure")
        self.svg = svg
        self.to_scale = NOTE not in svg
        self.segs = [((float(a), float(b)), (float(c), float(d)))
                     for a, b, c, d in LINE.findall(svg)]
        if not self.segs:
            raise Unreadable("no segments are drawn")
        self.texts = [(kind, (float(x), float(y)), body)
                      for kind, x, y, body in TEXT.findall(svg)]
        self.vertices = self._vertices()
        self.marks = self._marks()
        self.squares = self._squares()
        self.points = self._points()
        self._label_marks()

    # ------------------------------------------------------------ recovery

    def _vertices(self) -> list[tuple]:
        out = []
        for a, b in self.segs:
            out += [a, b]
        for i, (p1, p2) in enumerate(self.segs):
            for p3, p4 in self.segs[i + 1:]:
                hit = _cross(p1, p2, p3, p4)
                if hit is not None:
                    out.append(hit)
        keep: list[tuple] = []
        for p in out:
            if not any(_dist(p, q) < 1.5 for q in keep):
                keep.append(p)
        return keep

    def near_vertex(self, p, tol=2.5):
        best = min(self.vertices, key=lambda q: _dist(p, q), default=None)
        if best is None or _dist(p, best) > tol:
            return None
        return best

    def _marks(self) -> list[Mark]:
        """Every marked angle, measured off the lines rather than off the arc.

        An arc is only twenty pixels across and its ends are rounded to a tenth
        of a pixel, which leaves half a degree of slop -- enough to lose an
        item whose options are a degree apart. So the arc is used only to say
        *which* two rays are marked, and the angle itself is then measured
        between the drawn lines, which run for hundreds of pixels and are good
        to a twentieth of a degree.
        """
        out = []
        for x1, y1, r, x2, y2 in ARC.findall(self.svg):
            p1, p2, r = (float(x1), float(y1)), (float(x2), float(y2)), float(r)
            for c in _centres(p1, p2, r):
                v = self.near_vertex(c, 3.0)
                if v is None:
                    continue
                rays = self.rays_at(v)
                d1, d2 = _snap(_dir(v, p1), rays), _snap(_dir(v, p2), rays)
                if d1 is None or d2 is None:
                    raise Bad("an angle arc does not open along two drawn lines")
                span = abs((d1 - d2 + 180.0) % 360.0 - 180.0)
                out.append(Mark(v, span, d1, d2, r))
                break
            else:
                raise Unreadable("an angle arc is not centred on any drawn vertex")
        return out

    def rays_at(self, v) -> list[float]:
        """The directions of every drawn line leaving the point v."""
        out = []
        for p, q in self.segs:
            if _off_segment(v, p, q) > 0.9:
                continue
            for end in (p, q):
                if _dist(v, end) > 4.0:
                    d = _dir(v, end)
                    if not any(abs((d - e + 180.0) % 360.0 - 180.0) < 0.4
                               for e in out):
                        out.append(d)
        return out

    def _squares(self) -> list[tuple]:
        out = []
        for a, b, c, d, e, f in SQUARE.findall(self.svg):
            p1, p2, p3 = ((float(a), float(b)), (float(c), float(d)),
                          (float(e), float(f)))
            v = self.near_vertex((p1[0] + p3[0] - p2[0], p1[1] + p3[1] - p2[1]), 3.0)
            if v is None:
                raise Unreadable("a right-angle square is not at a drawn vertex")
            if abs(_between(v, p1, p3) - 90.0) > 1.0:
                raise Unreadable(f"a right-angle square marks "
                                 f"{_between(v, p1, p3):.1f} degrees")
            out.append(v)
        return out

    def _points(self) -> dict:
        """Point names read off the drawing, by the vertex each sits next to."""
        out = {}
        for kind, pos, body in self.texts:
            if DEG in body or not re.fullmatch(r"[A-Za-zℓ][A-Za-z0-9]?", body):
                continue
            near = sorted(self.vertices, key=lambda q: _dist(pos, q))
            if not near or _dist(pos, near[0]) > 46.0:
                continue
            out.setdefault(body, []).append(near[0])
        return {k: v[0] for k, v in out.items() if len(v) == 1}

    def _label_marks(self):
        """Attach each angle's printed name to the arc it belongs to.

        A reader decides this the way a person does: the number that names an
        angle sits *inside* the angle and *nearest* its vertex. So a text is a
        candidate for an arc when it falls in that arc's wedge and within a
        plausible radius, and the nearest candidate wins. If the runner-up is
        nearly as near, nobody can tell which angle the number names and the
        figure is reported rather than guessed at.
        """
        cands = []
        for i, m in enumerate(self.marks):
            span = (m.d2 - m.d1) % 360.0
            lo, hi = (m.d1, m.d2) if span <= 180.0 else (m.d2, m.d1)
            width = (hi - lo) % 360.0
            for j, (kind, pos, body) in enumerate(self.texts):
                if not body.endswith(DEG):
                    continue
                d = _dist(m.vertex, pos)
                if not (m.radius * 0.7 <= d <= m.radius * 6.0 + 30.0):
                    continue
                inside = (_dir(m.vertex, pos) - lo) % 360.0
                if not (-7.0 <= inside <= width + 7.0
                        or inside >= 353.0):
                    continue
                cands.append((d, i, j))
        cands.sort()
        taken_arc, taken_text = {}, set()
        for d, i, j in cands:
            if i in taken_arc or j in taken_text:
                continue
            taken_arc[i], _ = j, taken_text.add(j)
        for i, m in enumerate(self.marks):
            if i not in taken_arc:
                continue
            mine = sorted(d for d, k, _ in cands if k == i)
            if len(mine) > 1 and mine[1] < 1.3 * mine[0]:
                raise Bad("two printed labels sit equally close to the same angle, "
                          "so which one names it is not decidable")
            m.label = self.texts[taken_arc[i]][2]

    # -------------------------------------------------------------- reading

    def angle_named(self, name: str) -> float:
        """The drawn measure of the angle three named points make."""
        a, v, b = name[0], name[1], name[2]
        for n in (a, v, b):
            if n not in self.points:
                raise Unreadable(f"the figure does not name a point {n!r}")
        return _between(self.points[v], self.points[a], self.points[b])

    def marked(self, label: str) -> list[float]:
        return [m.span for m in self.marks if m.label == label]

    def one_marked(self, label: str) -> float:
        hit = self.marked(label)
        if len(hit) != 1:
            raise Unreadable(f"{len(hit)} angles in the figure are marked {label!r}")
        return hit[0]

    def length(self, a: str, b: str) -> float:
        if a not in self.points or b not in self.points:
            raise Unreadable(f"the figure does not name both {a!r} and {b!r}")
        return _dist(self.points[a], self.points[b])


def _snap(d: float, rays: list[float], tol: float = 3.5):
    """The drawn ray an arc's end points along, or None when it points nowhere."""
    best = min(rays, key=lambda e: abs((d - e + 180.0) % 360.0 - 180.0),
               default=None)
    if best is None or abs((d - best + 180.0) % 360.0 - 180.0) > tol:
        return None
    return best


def _off_segment(v, p, q) -> float:
    """How far v is from the segment pq, in pixels."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    n = dx * dx + dy * dy
    if n < 1e-9:
        return _dist(v, p)
    t = max(0.0, min(1.0, ((v[0] - p[0]) * dx + (v[1] - p[1]) * dy) / n))
    return _dist(v, (p[0] + t * dx, p[1] + t * dy))


def _cross(p1, p2, p3, p4):
    """Where two drawn segments cross, if they do so away from their ends."""
    d1 = (p2[0] - p1[0], p2[1] - p1[1])
    d2 = (p4[0] - p3[0], p4[1] - p3[1])
    det = d1[0] * (-d2[1]) - (-d2[0]) * d1[1]
    if abs(det) < 1e-9:
        return None
    bx, by = p3[0] - p1[0], p3[1] - p1[1]
    t = (bx * (-d2[1]) - (-d2[0]) * by) / det
    u = (d1[0] * by - bx * d1[1]) / det
    if not (0.02 < t < 0.98 and 0.02 < u < 0.98):
        return None
    return (p1[0] + t * d1[0], p1[1] + t * d1[1])


def _centres(p1, p2, r):
    d = _dist(p1, p2)
    if d > 2 * r + 0.5:
        return []
    h2 = max(r * r - d * d / 4.0, 0.0)
    h = math.sqrt(h2)
    mx, my = (p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0
    nx, ny = -(p2[1] - p1[1]) / d, (p2[0] - p1[0]) / d
    return [(mx + h * nx, my + h * ny), (mx - h * nx, my - h * ny)]


# ================================================== the shared assertions

def settle(item, hits: list[bool], what: str) -> str:
    """Exactly one option is right, and it is the one the key points at."""
    opts = options(item)
    right = [opts[i] for i, ok in enumerate(hits) if ok]
    if len(right) != 1:
        raise Bad(f"{len(right)} of the four options are correct ({what}): "
                  f"{right or opts}")
    if right[0] != keyed(item):
        raise Bad(f"the key points at {keyed(item)!r} but {right[0]!r} is the one "
                  f"that is correct ({what})")
    return what


def near(a: float, b: float, tol: float = 0.05) -> bool:
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


def hits_value(item, target: float, tol: float = 1e-6) -> list[bool]:
    out = []
    for text in options(item):
        v = value(text)
        out.append(v is not None and abs(v - target) <= tol * max(1.0, abs(target)))
    return out


def check_answer(item, target: float, what: str, tol: float = 1e-6) -> str:
    """The item's own answer, whichever format it is in, is `target`.

    `tol` is relative, and says how precise the reading was: a value computed
    from the printed numbers is exact, while one measured off the drawing is
    only as good as the pixels it was measured from.
    """
    if item.fmt == "spr":
        v = value(item.answer)
        if v is None or abs(v - target) > tol * max(1.0, abs(target)):
            raise Bad(f"the grid-in answer is {item.answer!r} but the page gives "
                      f"{target} ({what})")
        return what
    return settle(item, hits_value(item, target, tol), what)


# ================================== the figure agrees with the page it is on

LETTER_ANGLE = re.compile(r"^(\d*)([a-z])" + DEG + r"$")
ASSIGN = re.compile(r"\b([a-z]) = (\d+)\b")


def audit_figure(item, answer: float | None, unknown: str | None):
    """Every angle the figure marks is the angle the page says it is.

    A number printed beside an arc has to be the arc's own measure; a letter
    the stem gives a value to has to be that value; two arcs marked with the
    same letter have to be the same size; and the letter the question asks for
    has to be the answer. A figure the template drew from stale parameters
    fails here and passes everywhere else.
    """
    if not item.figure:
        return
    fig = Drawn(item.figure)
    if not fig.marks:
        return
    given = {m.group(1): float(m.group(2)) for m in ASSIGN.finditer(item.stem)}
    seen: dict[str, list[float]] = {}
    for m in fig.marks:
        if m.label is None:
            continue
        seen.setdefault(m.label, []).append(m.span)
    for label, spans in seen.items():
        if max(spans) - min(spans) > TOL:
            raise Bad(f"two angles both marked {label!r} are drawn {min(spans):.1f} "
                      f"and {max(spans):.1f} degrees apart")
        drawn = sum(spans) / len(spans)
        plain = label.rstrip(DEG)
        if plain.replace(".", "").isdigit():
            if fig.to_scale and abs(drawn - float(plain)) > TOL:
                raise Bad(f"the figure marks {label!r} on an angle it draws as "
                          f"{drawn:.1f} degrees")
            continue
        hit = LETTER_ANGLE.match(label)
        if hit is None:
            continue
        mult = float(hit.group(1) or 1), hit.group(2)
        if mult[1] in given and fig.to_scale:
            if abs(drawn - mult[0] * given[mult[1]]) > TOL:
                raise Bad(f"the stem says {mult[1]} = {given[mult[1]]} but the "
                          f"figure draws {label!r} as {drawn:.1f} degrees")
        if answer is not None and unknown == mult[1] and fig.to_scale:
            if abs(drawn - mult[0] * answer) > TOL:
                raise Bad(f"the answer is {answer} but the figure draws {label!r} "
                          f"as {drawn:.1f} degrees")


def question(stem: str) -> str:
    """The sentence that asks something -- never the ones that state the givens.

    A stem says "The measure of angle JKL is 97 degrees ... What is the measure
    of angle KJL?", so a reader that takes the first angle it sees measures the
    given rather than the answer. Everything asked for is read out of the final
    question alone.
    """
    parts = re.split(r"(?<=[.?]) +", stem.strip())
    return parts[-1] if parts else stem


def asked_letter(stem: str) -> str | None:
    m = re.search(r"value of ([a-z])\b", question(stem))
    return m.group(1) if m else None


def asked_angle(stem: str) -> str | None:
    m = re.search(r"measure(?:, in degrees,)? of (?:" + ANG + r"|angle )"
                  r"([A-Z]{3})\b", question(stem))
    return m.group(1) if m else None


# ==================================== the angle-chasing templates, one by one

def from_marked_unknown(item) -> str:
    """The answer is the angle the figure marks with the stem's own letter."""
    letter = asked_letter(item.stem)
    if letter is None:
        raise Unreadable("this stem does not ask for a lettered value")
    fig = Drawn(item.figure)
    if not fig.to_scale:
        raise Unreadable("this figure is not drawn to scale")
    drawn = fig.one_marked(letter + DEG)
    audit_figure(item, drawn, letter)
    return check_answer(item, round(drawn), f"the figure draws {letter} as "
                                            f"{drawn:.1f} degrees")


def from_named_angle(item) -> str:
    """The answer is the angle the drawing puts at three named points."""
    name = asked_angle(item.stem)
    if name is None:
        raise Unreadable("this stem does not ask for a named angle")
    fig = Drawn(item.figure)
    drawn = fig.angle_named(name)
    audit_figure(item, None, None)
    return check_answer(item, round(drawn),
                        f"the drawing puts {drawn:.1f} degrees at {name}")


def check_triangle_sum(item) -> str:
    stem = item.stem
    if "right triangle shown" in stem:
        return from_marked_unknown(item)
    degs = degrees_in(stem)
    if "each" in stem:
        if len(degs) != 1:
            raise Unreadable("an equal-angle stem with the wrong count of measures")
        target = 180 - 2 * degs[0]
    elif "right angle" in stem or "right triangle" in stem:
        if len(degs) != 1:
            raise Unreadable("a right-triangle stem with the wrong count of measures")
        target = 90 - degs[0]
    else:
        if len(degs) != 2:
            raise Unreadable("a plain angle-sum stem with the wrong count")
        target = 180 - degs[0] - degs[1]
    return check_answer(item, target, f"the printed angles leave {target} degrees")


def check_isosceles_possible(item) -> str:
    degs = degrees_in(item.stem)
    if len(degs) != 1:
        raise Unreadable("this stem does not print exactly one angle")
    a = degs[0]

    def possible(b: float) -> bool:
        c = 180.0 - a - b
        if min(a, b, c) <= 1e-9:
            return False
        return (abs(a - b) < 1e-9 or abs(a - c) < 1e-9 or abs(b - c) < 1e-9)

    hits = []
    for text in options(item):
        v = value(text)
        if v is None:
            raise Unreadable(f"option {text!r} is not a measure")
        hits.append(not possible(v))
    return settle(item, hits, f"only one option is impossible beside {a} degrees")


def check_angle_algebra(item) -> str:
    fig = Drawn(item.figure)
    label = next((m.label for m in fig.marks
                  if m.label and LETTER_ANGLE.match(m.label)
                  and LETTER_ANGLE.match(m.label).group(2) == "b"), None)
    if label is None:
        raise Unreadable("the figure marks no multiple of b")
    mult = float(LETTER_ANGLE.match(label).group(1) or 1)
    drawn = fig.one_marked(label)
    audit_figure(item, None, None)
    target = drawn / mult
    return check_answer(item, round(target),
                        f"the figure draws {label} as {drawn:.1f} degrees")


def check_exterior_angle(item) -> str:
    if asked_letter(item.stem):
        return from_marked_unknown(item)
    return from_named_angle(item)


def check_transversal(item) -> str:
    """Two of the eight angles are marked; the drawing says how they relate."""
    fig = Drawn(item.figure)
    letter = asked_letter(item.stem)
    if letter is None:
        raise Unreadable("this stem does not ask for a lettered value")
    printed = [m for m in fig.marks if m.label and m.label.rstrip(DEG).isdigit()]
    wanted = [m for m in fig.marks if m.label == letter + DEG]
    if len(printed) != 1 or len(wanted) != 1:
        raise Unreadable("this figure does not mark exactly one number and one letter")
    given = float(printed[0].label.rstrip(DEG))
    gap = abs(printed[0].span - wanted[0].span)
    total = printed[0].span + wanted[0].span
    if gap <= TOL:
        target = given
        why = "the two marked angles are drawn equal"
    elif abs(total - 180.0) <= TOL:
        target = 180.0 - given
        why = "the two marked angles are drawn supplementary"
    else:
        raise Bad(f"the two marked angles are drawn {printed[0].span:.1f} and "
                  f"{wanted[0].span:.1f} degrees, which are neither equal nor "
                  f"supplementary")
    if fig.to_scale and abs(wanted[0].span - target) > TOL:
        raise Bad(f"the figure draws {letter} as {wanted[0].span:.1f} degrees "
                  f"but the page makes it {target}")
    return check_answer(item, target, why)


def check_transversal_proof(item) -> str:
    """Only a fact about the far crossing can make the two lines parallel.

    The figure is drawn with the lines already parallel, so each unknown's
    drawn angle is either the given one or its supplement; a statement about an
    unknown at the *same* crossing as the given angle is true whatever the far
    line does, and one at the far crossing is sufficient exactly when it names
    the value the parallel drawing shows.
    """
    fig = Drawn(item.figure)
    printed = [m for m in fig.marks if m.label and m.label.rstrip(DEG).isdigit()]
    if len(printed) != 1:
        raise Unreadable("this figure does not mark exactly one number")
    given, here = float(printed[0].label.rstrip(DEG)), printed[0].vertex
    drawn = {m.label.rstrip(DEG): m for m in fig.marks
             if m.label and not m.label.rstrip(DEG).isdigit()}
    hits = []
    for text in options(item):
        m = re.fullmatch(r"([a-z]) = (\d+)", text.strip())
        if m is None:
            raise Unreadable(f"option {text!r} is not an angle statement")
        name, want = m.group(1), float(m.group(2))
        if name not in drawn:
            raise Unreadable(f"the figure marks no angle {name!r}")
        mark = drawn[name]
        if abs(mark.span - printed[0].span) <= TOL:
            needs = given
        elif abs(mark.span + printed[0].span - 180.0) <= TOL:
            needs = 180.0 - given
        else:
            raise Bad(f"{name} is drawn {mark.span:.1f} degrees beside a "
                      f"{printed[0].span:.1f} degree angle, which is neither equal "
                      f"nor supplementary although the lines are drawn parallel")
        far = _dist(mark.vertex, here) > 8.0
        hits.append(far and abs(want - needs) < 1e-9)
    return settle(item, hits, "only a fact about the other crossing settles it")


def check_transversal_inequality(item) -> str:
    fig = Drawn(item.figure)
    spans = sorted(m.span for m in fig.marks if m.label)
    if len(spans) != 2 or abs(sum(spans) - 180.0) > TOL:
        raise Bad(f"the two marked angles are drawn {spans}, which do not make a "
                  f"straight angle")
    m = re.search(r"If ([a-z]) < (\d+)", item.stem)
    if m is None:
        raise Unreadable("this stem states no bound")
    var, bound = m.group(1), float(m.group(2))
    other = next(n for n in ("x", "y", "w", "z")
                 if n != var and (n + DEG) in item.figure)
    sample = [bound * f for f in (0.05, 0.2, 0.5, 0.8, 0.95, 0.999)]
    hits = []
    for text in options(item):
        f = _inequality(text, var, other)
        hits.append(all(f(y, 180.0 - y) for y in sample))
    return settle(item, hits, f"only one option holds for every {var} below {bound}")


def _inequality(text: str, var: str, other: str):
    body = text.replace(MINUS, "-").strip()
    m = re.fullmatch(r"([a-z](?: \+ [a-z])?) ([<>]) (\d+)", body)
    if m is None:
        raise Unreadable(f"option {text!r} is not an inequality")
    left, rel, rhs = m.group(1), m.group(2), float(m.group(3))

    def f(y, x, left=left, rel=rel, rhs=rhs):
        env = {var: y, other: x}
        v = sum(env[t] for t in left.split(" + "))
        return v < rhs if rel == "<" else v > rhs
    return f


def check_eight_angles(item) -> str:
    m = re.search(r"\((\d+)x " + MINUS + r" (\d+)\)" + DEG, item.stem)
    if m is None:
        raise Unreadable("this stem does not print the angle as mx - c")
    a, c = float(m.group(1)), float(m.group(2))
    reach = [(4 * a, -4 * c), (2 * a, 180 - 2 * c), (0.0, 360.0),
             (-2 * a, 540 + 2 * c), (-4 * a, 720 + 4 * c)]
    hits = []
    for text in options(item):
        coef, const = _linear(text)
        hits.append(not any(abs(coef - p) < 1e-9 and abs(const - q) < 1e-9
                            for p, q in reach))
    return settle(item, hits, "only one expression is not a sum of four of the eight")


def _linear(text: str) -> tuple[float, float]:
    body = text.replace(MINUS, "-").replace(",", "").replace(" ", "")
    m = re.fullmatch(r"(-?\d*)x([+-]\d+)?", body)
    if m:
        head = m.group(1)
        coef = -1.0 if head == "-" else (1.0 if head == "" else float(head))
        return coef, float(m.group(2) or 0)
    m = re.fullmatch(r"-?\d+", body)
    if m:
        return 0.0, float(body)
    raise Unreadable(f"option {text!r} is not a linear expression in x")


def check_two_transversals(item) -> str:
    fig = Drawn(item.figure)
    spans = fig.marked("w" + DEG)
    if len(spans) != 2:
        raise Unreadable("this figure does not mark two equal angles")
    if abs(spans[0] - spans[1]) > TOL:
        raise Bad(f"the two angles marked w are drawn {spans[0]:.1f} and "
                  f"{spans[1]:.1f} degrees")
    audit_figure(item, None, None)
    drawn = sum(spans) / 2.0
    return check_answer(item, round(drawn * 2) / 2.0,
                        f"the figure draws each w as {drawn:.1f} degrees")


# ================================================ the similarity templates

def check_similar_angle(item) -> str:
    """A similarity carries the angle across untouched, whatever k is.

    One of the four stems prints the angle only in the picture, so when the
    prose does not carry it the figure is read for it instead -- and where both
    carry it, the two have to agree.
    """
    degs = degrees_in(item.stem)
    drawn = None
    if item.figure:
        fig = Drawn(item.figure)
        numbered = [m for m in fig.marks
                    if m.label and m.label.rstrip(DEG).replace(".", "").isdigit()]
        if len(numbered) == 1:
            drawn = numbered[0]
            printed = float(drawn.label.rstrip(DEG))
            if abs(drawn.span - printed) > TOL:
                raise Bad(f"the figure marks {printed} on an angle it draws as "
                          f"{drawn.span:.1f} degrees")
    if len(degs) == 1:
        target = degs[0]
        if drawn is not None and abs(float(drawn.label.rstrip(DEG)) - target) > TOL:
            raise Bad(f"the stem prints {target} but the figure marks "
                      f"{drawn.label!r}")
    elif drawn is not None:
        target = float(drawn.label.rstrip(DEG))
    else:
        raise Unreadable("neither the stem nor the figure prints one angle")
    return check_answer(item, target, f"a similarity keeps the angle at {target}")


def check_similar_side(item) -> str:
    m = re.search(r"is (\d+) times the length", item.stem)
    n = re.search(r"measure of side [A-Z]{2} is (\d+)", item.stem)
    if not m or not n:
        raise Unreadable("this stem does not print a scale factor and a side")
    target = float(m.group(1)) * float(n.group(1))
    return check_answer(item, target, f"the side scales to {target}")


def check_similar_side_story(item) -> str:
    """The story siblings print two numbers: the scale factor before "times", and a side."""
    m = re.search(r"(\d+) times", item.stem)
    nums = numbers(item.stem)
    if not m or len(nums) != 2:
        raise Unreadable("this stem does not print one scale factor and one side")
    k = float(m.group(1))
    nums.remove(k)
    target = k * nums[0]
    return check_answer(item, target, f"the side scales to {target}")


def check_shadow(item) -> str:
    nums = numbers(item.stem)
    if "Washington" in item.stem or "closest to the height" in item.stem:
        s1, s2, h1 = nums[0], nums[1], nums[2]
    else:
        h1, s1, s2 = nums[0], nums[1], nums[2]
    exact = h1 * s2 / s1
    if "closest" not in item.stem:
        return check_answer(item, exact, f"the proportion gives {exact}")
    gaps = [abs((value(t) or 1e9) - exact) for t in options(item)]
    best = min(gaps)
    if gaps.count(best) != 1:
        raise Bad(f"two options are equally close to {exact}: {options(item)}")
    return settle(item, [g == best for g in gaps],
                  f"one option is nearest to {exact:.3f}")


def check_parallel_segments(item) -> str:
    m = re.search(r"If ([A-Z]{2}) = ([\d.]+), ([A-Z]{2}) = ([\d.]+), and "
                  r"([A-Z]{2}) = ([\d.]+)", item.stem)
    if m is None:
        raise Unreadable("this stem does not print three lengths")
    ab, bc, fe = float(m.group(2)), float(m.group(4)), float(m.group(6))
    exact = fe * bc / ab
    fig = Drawn(item.figure)
    on_first = fig.length(m.group(1)[0], m.group(1)[1]) / fig.length(
        m.group(1)[0], m.group(3)[1])
    if abs(on_first - ab / (ab + bc)) > 0.02:
        raise Bad(f"the figure divides the first transversal {on_first:.3f} of the "
                  f"way along, not {ab / (ab + bc):.3f}")
    gaps = [abs((value(t) or 1e9) - exact) for t in options(item)]
    best = min(gaps)
    if best > 0.06:
        raise Bad(f"no option is within a tenth of {exact:.4f}")
    if gaps.count(best) != 1:
        raise Bad(f"two options round to the same tenth of {exact:.4f}")
    return settle(item, [g == best for g in gaps],
                  f"one option is {exact:.4f} to the nearest tenth")


def check_ratio_match(item) -> str:
    """Each option is a ratio of two drawn sides, and only one matches."""
    fig = Drawn(item.figure)
    m = re.search(r"ratio ([A-Z]{2})/([A-Z]{2})", item.stem)
    if m is None:
        raise Unreadable("this stem does not print the ratio asked about")
    target = fig.length(*m.group(1)) / fig.length(*m.group(2))
    hits = []
    for text in options(item):
        pair = re.fullmatch(r"([A-Z]{2})/([A-Z]{2})", text.strip())
        if pair is None:
            raise Unreadable(f"option {text!r} is not a ratio")
        hits.append(abs(fig.length(*pair.group(1)) / fig.length(*pair.group(2))
                        - target) < 0.01 * target)
    return settle(item, hits, f"only one drawn ratio equals {target:.4f}")


def check_similar_needed(item) -> str:
    degs = degrees_in(item.stem)
    if len(degs) != 4 or degs[0] != degs[2] or degs[1] != degs[3]:
        raise Bad(f"the two triangles are not given the same pair of angles: {degs}")
    hits = [t.strip().lower().startswith("no additional") for t in options(item)]
    return settle(item, hits, "two equal pairs of angles already settle it")


def check_similar_needed_counts(item) -> str:
    """Count the angles the stem gives each triangle; an option is right when
    it is the least that brings both to two known angles."""
    known = {}
    for sentence in re.split(r"(?<=\.) ", item.stem):
        tri = re.search(r"In triangle ([A-Z]{3}),", sentence)
        if tri:
            known[tri.group(1)] = set(re.findall(r"angle ([A-Z]) is \d+" + DEG,
                                                 sentence))
    if len(known) != 2:
        raise Unreadable("this stem does not describe two triangles")
    (one, a), (two, b) = known.items()

    def settled(extra: set) -> bool:
        return all(len(k | (extra & set(t))) >= 2 for t, k in ((one, a), (two, b)))

    hits = []
    for text in options(item):
        t = text.strip()
        if t.startswith("No additional"):
            hits.append(settled(set()))
            continue
        if t.startswith("The length of side"):
            hits.append(False)
            continue
        angles = set(re.findall(r"angle ([A-Z])", t))
        if not angles or not t.startswith("The measure of angle"):
            raise Unreadable(f"option {t!r} is not a measurement")
        new = angles - a - b
        # right when it settles both triangles and none of it was already known
        hits.append(settled(new) and not settled(set()) and new == angles
                    and all(settled(new - {v}) is False for v in new))
    return settle(item, hits, "only one option is exactly what settles both "
                              "triangles")


def check_similar_sufficient(item) -> str:
    m = re.search(r"angles ([A-Z]) and ([A-Z]) each have measure (\d+)", item.stem)
    if m is None:
        raise Unreadable("this stem does not print the shared angle")
    shared = float(m.group(3))
    first = re.search(r"triangles ([A-Z])([A-Z])([A-Z]) and ([A-Z])([A-Z])([A-Z])",
                      item.stem)
    if first is None:
        raise Unreadable("this stem does not name the two triangles")
    L, M, N, R, S, T = first.groups()
    hits = []
    for text in options(item):
        hits.append(_settles(text, shared, M, N, S, T))
    return settle(item, hits, "only a second pair of angles proves it")


def _settles(text: str, shared: float, M, N, S, T) -> bool:
    m = re.fullmatch(r"The measures of angles ([A-Z]) and ([A-Z]) are (\d+)"
                     + DEG + r" and (\d+)" + DEG + r", respectively\.", text.strip())
    if m is None:
        return False                      # a pair of sides opposite the given angles
    v1, v2, a1, a2 = m.group(1), m.group(2), float(m.group(3)), float(m.group(4))
    first = {M: a1, N: 180.0 - shared - a1}
    if v1 != M:
        return False
    second = {S: a2, T: 180.0 - shared - a2} if v2 == S else \
             ({T: a2, S: 180.0 - shared - a2} if v2 == T else None)
    if second is None:
        return False
    return abs(first[M] - second[S]) < 1e-9 and abs(first[N] - second[T]) < 1e-9


def check_similar_sufficient_strict(item) -> str:
    """Stricter than the parent's check: an angle option is sufficient when it
    makes the two triangles agree in angles in vertex order OR as a set, and a
    pair of sides opposite the given angles is sufficient when their ratio
    matches and the side opposite is at least the side beside the angle
    (side-side-angle then fixes each triangle). Exactly one may hold."""
    m = re.search(r"angles ([A-Z]) and ([A-Z]) each have measure (\d+)", item.stem)
    first = re.search(r"triangles ([A-Z])([A-Z])([A-Z]) and ([A-Z])([A-Z])([A-Z])",
                      item.stem)
    sides = re.search(r"([A-Z]{2}) = (\d+), and ([A-Z]{2}) = (\d+)\.", item.stem)
    if m is None or first is None or sides is None:
        raise Unreadable("this stem does not print the shared angle, the triangles "
                         "and the two sides")
    shared = float(m.group(3))
    L, M, N, R, S, T = first.groups()
    ln, rt = float(sides.group(2)), float(sides.group(4))
    hits = []
    for text in options(item):
        if _settles(text, shared, M, N, S, T):
            hits.append(True)
            continue
        ang = re.fullmatch(r"The measures of angles ([A-Z]) and ([A-Z]) are (\d+)"
                           + DEG + r" and (\d+)" + DEG + r", respectively\.",
                           text.strip())
        if ang is not None:
            v1, v2, a1, a2 = ang.groups()
            if v1 not in (M, N) or v2 not in (S, T):
                hits.append(False)
                continue
            set1 = sorted([shared, float(a1), 180.0 - shared - float(a1)])
            set2 = sorted([shared, float(a2), 180.0 - shared - float(a2)])
            hits.append(all(abs(x - y) < 1e-9 for x, y in zip(set1, set2)))
            continue
        sd = re.fullmatch(r"([A-Z]{2}) = (\d+) and ([A-Z]{2}) = (\d+)", text.strip())
        if sd is None:
            raise Unreadable(f"an option this check cannot read: {text!r}")
        mn, st = float(sd.group(2)), float(sd.group(4))
        hits.append(abs(st * ln - mn * rt) < 1e-9 and mn >= ln)
    return settle(item, hits, "only a second pair of angles proves it")


def check_vertical_similar(item) -> str:
    """Every printed length is drawn to one scale, and the answer is measured."""
    fig = Drawn(item.figure)
    if re.search(r"([A-Z]{2}) and ([A-Z]{2}) intersect at point ([A-Z])",
                 item.stem) is None:
        raise Unreadable("this stem does not say which segments cross")
    pairs = [(name, float(size))
             for name, size in re.findall(r"([A-Z]{2}) = (\d+)", item.stem)]
    if len(pairs) < 4:
        raise Unreadable("this stem does not print four lengths")
    k = _drawn_scale(fig, [((n[0], n[1]), v) for n, v in pairs])
    ask = re.search(r"length of ([A-Z]{2})\?", item.stem)
    if ask is None:
        raise Unreadable("this stem does not say which length is asked for")
    target = fig.length(ask.group(1)[0], ask.group(1)[1]) / k
    return check_answer(item, target, f"the drawing makes it {target:.3f}", 0.012)


def _drawn_scale(fig: Drawn, pairs) -> float:
    """Pixels per printed unit, and a complaint if the figure uses two scales."""
    vals = [fig.length(a, b) / v for (a, b), v in pairs]
    if max(vals) - min(vals) > 0.02 * max(vals):
        raise Bad(f"the figure draws the printed lengths to different scales: "
                  f"{[round(v, 4) for v in vals]}")
    return sum(vals) / len(vals)


def check_altitude_legs(item) -> str:
    """The two legs are printed beside the drawing; the altitude is measured off it."""
    fig = Drawn(item.figure)
    legs = sorted(float(v) for v in re.findall(
        r'<text class="lb" x="[-\d.]+" y="[-\d.]+" text-anchor="\w+">(\d+)</text>',
        item.figure))
    if len(legs) != 2:
        raise Unreadable("this figure does not label exactly two legs")
    ask = re.search(r"length of ([A-Z])([A-Z])", item.stem)
    if ask is None:
        raise Unreadable("this stem does not say which length is asked for")
    apex, foot = ask.group(1), ask.group(2)
    if len(fig.squares) != 2:
        raise Bad(f"{len(fig.squares)} right angles are drawn, not two")
    named = sorted(fig.points)
    if len(named) != 4 or apex not in named or foot not in named:
        raise Unreadable(f"this figure names {named}, not four points including "
                         f"{apex} and {foot}")
    ends = [n for n in named if n not in (apex, foot)]
    # the right angle at the apex is between the two ends of the hypotenuse
    if abs(_between(fig.points[apex], fig.points[ends[0]], fig.points[ends[1]])
           - 90.0) > TOL:
        raise Bad(f"the angle drawn at {apex} is "
                  f"{_between(fig.points[apex], fig.points[ends[0]], fig.points[ends[1]]):.1f} "
                  f"degrees, not a right angle")
    drawn_legs = sorted((fig.length(apex, e), e) for e in ends)
    k = _drawn_scale(fig, [((apex, e), leg)
                           for (_, e), leg in zip(drawn_legs, legs)])
    hyp = math.hypot(*legs)
    if abs(fig.length(*ends) / k - hyp) > 0.02 * hyp:
        raise Bad(f"the drawn hypotenuse is {fig.length(*ends) / k:.3f} but the "
                  f"labelled legs make it {hyp:.3f}")
    target = fig.length(apex, foot) / k
    if abs(target - legs[0] * legs[1] / hyp) > 0.02 * max(target, 1e-9):
        raise Bad(f"the drawn altitude is {target:.3f} but the labelled legs make "
                  f"it {legs[0] * legs[1] / hyp:.3f}")
    return check_answer(item, target,
                        f"the drawing makes the altitude {target:.3f}", 0.012)


def check_geometric_mean(item) -> str:
    """The printed lengths fix the scale; the answer is read off the drawing."""
    fig = Drawn(item.figure)
    pairs = []
    for a, b, text in re.findall(r"\b([A-Z])([A-Z]) = ([\d./]+)(?= and |\. )",
                                 item.stem):
        v = value(text)
        if v is not None and a in fig.points and b in fig.points:
            pairs.append(((a, b), v))
    if not pairs:
        raise Unreadable("this stem prints no length this reader can parse")
    k = _drawn_scale(fig, pairs)
    ask = re.search(r"length of ([A-Z])([A-Z])", item.stem)
    if ask is None:
        raise Unreadable("this stem does not say which length is asked for")
    target = fig.length(ask.group(1), ask.group(2)) / k
    return check_answer(item, target, f"the drawing makes it {target:.3f}", 0.012)


def check_parallel_cut_area(item) -> str:
    m = re.search(r"length of ([A-Z]{2}) is ([\d.]+) units, the length of ([A-Z]{2}) "
                  r"is ([\d.]+) units, and the area of triangle [A-Z]{3} is "
                  r"([\d.,]+) square units", item.stem)
    if m is None:
        raise Unreadable("this stem does not print the three measurements")
    rt, lk, area = (float(m.group(2)), float(m.group(4)),
                    float(m.group(5).replace(",", "")))
    st = 2 * area / rt
    target = st * (1 - lk / rt)
    return check_answer(item, target, f"the similar triangle leaves {target:.4f}")


def check_area_range(item) -> str:
    m = re.search(r"at least (\d+) but no more than (\d+)", item.stem)
    if m is None:
        raise Unreadable("this stem does not print an area range")
    lo, hi = float(m.group(1)), float(m.group(2))
    sides = re.findall(r'<text class="lb" x="[-\d.]+" y="[-\d.]+" '
                       r'text-anchor="\w+">(\d+)</text>', item.figure or "")
    if len(sides) != 2:
        raise Unreadable("this figure does not label the two pieces of the base")
    d1, d2 = float(sides[0]), float(sides[1])
    ys = [y for y in range(1, 400) if lo <= (d1 + d2) * y / 2 <= hi]
    got = value(item.answer)
    if got is None:
        raise Bad(f"the answer {item.answer!r} is not a number")
    ok = [y for y in ys if abs(d1 * y / (d1 + d2) - got) < 1e-9]
    if not ok:
        raise Bad(f"{got} is not d1*y/(d1+d2) for any whole y between "
                  f"{ys[0] if ys else None} and {ys[-1] if ys else None}")
    return f"x = {got} comes from y = {ok[0]}"


# ================================ the kinds found in the Bluebook practice tests

def check_correspond(item) -> str:
    """Map the asked vertex back through the printed correspondence."""
    stem = item.stem
    tri = re.search(r"riangles? ([A-Z]{3})(?: is similar to triangle | and )([A-Z]{3})",
                    stem)
    if tri is None:
        raise Unreadable("this stem does not name two triangles")
    first, second = tri.group(1), tri.group(2)
    back = {}
    m = re.search(r"([A-Z]), ([A-Z]), and ([A-Z]) correspond to ([A-Z]), ([A-Z]), and "
                  r"([A-Z])", stem)
    if m:
        back = {m.group(4 + i): m.group(1 + i) for i in range(3)}
    m = m or re.search(r"([A-Z]) and ([A-Z]) correspond to ([A-Z]) and ([A-Z])", stem)
    if m and not back:
        back = {m.group(3): m.group(1), m.group(4): m.group(2)}
    m1 = re.search(r"where ([A-Z]) corresponds to ([A-Z])", stem)
    if m1:
        back = {m1.group(2): m1.group(1)}
    known = {v: float(d) for v, d in re.findall(
        r"(?:[Aa]ngle |" + ANG + r")([A-Z]) (?:is|has a measure of) (\d+)" + DEG, stem)}
    if "Right triangles" in stem and len(back) < 3:
        if item.figure:
            fig = Drawn(item.figure)
            right = [n for n, pt in fig.points.items()
                     if any(_dist(pt, v) < 3.0 for v in fig.squares)]
            r1 = [n for n in right if n in first]
            r2 = [n for n in right if n in second]
            if len(r1) != 1 or len(r2) != 1:
                raise Bad(f"the figure marks right angles at {right}")
            back[r2[0]] = r1[0]
            known[r1[0]] = 90.0
    if len(back) == 2:
        (x,) = set(second) - set(back)
        (y,) = set(first) - set(back.values())
        back[x] = y
    asked = re.search(r"measure of (?:angle |" + ANG + r")([A-Z])\??$", stem)
    if asked is None or asked.group(1) not in back:
        raise Unreadable("the asked angle cannot be carried back")
    src = back[asked.group(1)]
    if src in known:
        target = known[src]
    elif len(known) == 2:
        target = 180.0 - sum(known.values())
    else:
        raise Unreadable("not enough angles of the first triangle are known")
    return check_answer(item, target, f"{asked.group(1)} corresponds to {src}: {target}")


def _wedge_of(fig: Drawn, body: str) -> Mark:
    pos = next((p for _, p, b in fig.texts if b == body), None)
    if pos is None:
        raise Unreadable(f"the figure prints no {body!r}")
    best = None
    for m in fig.marks:
        mid = (m.d1 + ((m.d2 - m.d1) % 360.0 if (m.d2 - m.d1) % 360.0 <= 180.0
                       else -((m.d1 - m.d2) % 360.0)) / 2.0) % 360.0
        off = abs((_dir(m.vertex, pos) - mid + 180.0) % 360.0 - 180.0)
        if best is None or off < best[0]:
            best = (off, m)
    if best is None or best[0] > 30.0:
        raise Bad(f"the label {body!r} sits in no marked angle")
    return best[1]


def check_vertical_pair(item) -> str:
    fig = Drawn(item.figure)
    one, two = _wedge_of(fig, "1"), _wedge_of(fig, "2")
    if one is two:
        raise Bad("the two numbers name the same angle")
    given = degrees_in(item.stem)
    if len(given) != 1 or abs(one.span - given[0]) > TOL:
        raise Bad(f"angle 1 is drawn {one.span:.1f} degrees, the stem says {given}")
    return check_answer(item, round(two.span), f"angle 2 is drawn {two.span:.1f} degrees")


def _relation(fig: Drawn, a: Mark, b: Mark) -> str:
    if abs(a.span - b.span) <= TOL:
        return "equal"
    if abs(a.span + b.span - 180.0) <= TOL:
        return "supplementary"
    raise Bad(f"marks of {a.span:.1f} and {b.span:.1f} degrees are neither equal nor "
              f"supplementary")


def check_transversal_algebra(item) -> str:
    fig = Drawn(item.figure)
    mx, my, mz = (fig.one_marked(n + DEG) for n in "xyz")
    marks = {m.label: m for m in fig.marks}
    if _relation(fig, marks["x" + DEG], marks["y" + DEG]) != "equal":
        raise Bad("x and y are not drawn as equal angles")
    ex = re.search(r"x = (.+?) and y = (.+?), what", item.stem)
    if ex is None:
        raise Unreadable("this stem does not give x and y in k")
    (a1, b1), (a2, b2) = (_linear(t.replace("k", "x")) for t in ex.groups())
    k = (b2 - b1) / (a1 - a2)
    x = a1 * k + b1
    rel = _relation(fig, marks["x" + DEG], marks["z" + DEG])
    target = x if rel == "equal" else 180.0 - x
    return check_answer(item, round(target, 6), f"k = {k}, x = {x}, z is {rel} to x")


def check_transversal_compare(item) -> str:
    fig = Drawn(item.figure)
    printed = [m for m in fig.marks if m.label and m.label.rstrip(DEG).isdigit()]
    lettered = [m for m in fig.marks if m.label and not m.label.rstrip(DEG).isdigit()]
    if len(printed) != 1 or len(lettered) != 1:
        raise Unreadable("this figure does not mark one number and one letter")
    given = float(printed[0].label.rstrip(DEG))
    x = given if _relation(fig, printed[0], lettered[0]) == "equal" else 180.0 - given
    hits = []
    for text in options(item):
        m = re.fullmatch(r"The value of [a-z] is (less than|greater than|equal to) "
                         r"(\d+)\.", text)
        if m is None:
            if "cannot be determined" in text:
                hits.append(False)
                continue
            raise Unreadable(f"option {text!r} is not a comparison")
        n = float(m.group(2))
        hits.append({"less than": x < n, "greater than": x > n,
                     "equal to": abs(x - n) < 1e-9}[m.group(1)])
    return settle(item, hits, f"the figure makes the unknown {x}")


def check_angle_possible(item) -> str:
    degs = degrees_in(item.stem)
    if len(degs) != 1:
        raise Unreadable("this stem does not print one angle")
    room = 180.0 - degs[0]
    return settle(item, [0 < (value(t) or -1) < room for t in options(item)],
                  f"only one option is under {room}")


def check_angle_possible_acute(item) -> str:
    """An acute triangle: the option and the third angle it leaves are both
    strictly between 0 and 90."""
    degs = degrees_in(item.stem)
    if len(degs) != 1 or "is acute" not in item.stem:
        raise Unreadable("this stem does not print one angle of an acute triangle")
    a = degs[0]
    hits = []
    for t in options(item):
        v = value(t)
        if v is None:
            raise Unreadable(f"option {t!r} is not a measure")
        hits.append(0 < v < 90 and 0 < 180 - a - v < 90)
    return settle(item, hits, f"only one option keeps all three angles under 90 "
                              f"beside {a}")


def check_parallel_cut_ratio(item) -> str:
    bc = re.search(r"([A-Z]{2}) = (\d+)\. Point", item.stem)
    rel = re.search(r"and ([A-Z]{2}) = (\d+)([A-Z]{2})\. What", item.stem)
    side = re.search(r"on side ([A-Z])([A-Z]) such", item.stem)
    if not bc or not rel or not side:
        raise Unreadable("this stem does not print the side and the ratio")
    apex, n = side.group(1), float(rel.group(2))
    # the cut segment is to the parallel side as the piece at the shared apex is
    # to the whole side; the printed relation says which piece is n times the other
    share = n / (n + 1) if apex in rel.group(1) else 1 / (n + 1)
    target = float(bc.group(2)) * share
    return check_answer(item, target, f"the cut segment is {share:.4f} of the side")


def check_parallel_right_angle(item) -> str:
    m = re.search(r"angle ([A-Z])([A-Z])([A-Z]) is (\d+)" + DEG, item.stem)
    rt = re.search(r"angle ([A-Z]) is a right angle", item.stem)
    if not m or not rt:
        raise Unreadable("this stem does not print the given angle")
    g = float(m.group(4))
    vertex = m.group(2)
    on_hyp = re.search(r"point ([A-Z]) lies on ([A-Z])([A-Z])", item.stem)
    # the asked angle and the acute angle at the hypotenuse's end on the parallel
    # leg are same-side interior angles; the other acute angle is its complement
    leg_end = on_hyp.group(2)
    target = 180.0 - g if vertex == leg_end else 180.0 - (90.0 - g)
    return check_answer(item, target, f"the angle outside the small triangle is {target}")


def check_parallel_sum_grid(item) -> str:
    m = re.search(r"\((\d+)x " + MINUS + r" ([\d,]+)\)" + DEG, item.stem)
    if m is None:
        raise Unreadable("this stem does not print mx - c")
    a, c = float(m.group(1)), float(m.group(2).replace(",", ""))
    many = 4 if "all four" in item.stem else 3
    same = 4 - many
    one = -c                             # the given angle at x = 0
    target = same * one + many * (180.0 - one)
    return check_answer(item, target, f"the sum is {target} when x is 0")


def check_coordinate_similar(item) -> str:
    pts = [(float(a), float(b)) for a, b in
           re.findall(r"\((\d+), (\d+)\)", item.stem)]
    m = re.search(r"\((\d+), (\d+) \+ k\), and \((\d+) \+ k, (\d+)\)", item.stem)
    g = re.search(r"measure of " + ANG + r"([A-Z]) is t" + DEG, item.stem)
    asked = re.search(r"measure of " + ANG + r"([A-Z])\?$", item.stem)
    if len(pts) < 4 or not m or not g or not asked:
        raise Unreadable("this stem does not print both triangles")
    names = re.search(r"Triangles ([A-Z]{3}) and ([A-Z]{3})", item.stem)
    first, second = names.group(1), names.group(2)
    P1, Q1, R1 = pts[0], pts[1], pts[2]
    tri1 = dict(zip(first, (P1, Q1, R1)))

    def ang(v, a, b):
        u, w = (a[0] - v[0], a[1] - v[1]), (b[0] - v[0], b[1] - v[1])
        return math.degrees(math.acos((u[0] * w[0] + u[1] * w[1])
                                      / (math.hypot(*u) * math.hypot(*w))))
    gv = g.group(1)
    o = [tri1[n] for n in first if n != gv]
    t = ang(tri1[gv], *o)
    hits = [True] * 4
    for k in (0.5, 2.0, 7.0):
        L = pts[3]
        M = (float(m.group(1)), float(m.group(2)) + k)
        N = (float(m.group(3)) + k, float(m.group(4)))
        tri2 = dict(zip(second, (L, M, N)))
        av = asked.group(1)
        o2 = [tri2[n] for n in second if n != av]
        want = ang(tri2[av], *o2)
        for i, text in enumerate(options(item)):
            body = text.replace(MINUS, "-").replace(DEG, "")
            if not re.fullmatch(r"[\d tk+\-()]+", body):
                raise Unreadable(f"option {text!r} is not an expression in t and k")
            got = eval(body, {"__builtins__": {}}, {"t": t, "k": k})   # noqa: S307
            hits[i] = hits[i] and abs(got - want) < 1e-6
    return settle(item, hits, "only one expression gives the asked angle for every k")


def check_congruent_sufficient(item) -> str:
    names = re.search(r"In triangles ([A-Z]{3}) and ([A-Z]{3})", item.stem)
    if names is None:
        raise Unreadable("this stem does not name two triangles")
    first, second = set(names.group(1)), set(names.group(2))
    if len(re.findall(r"each have measure", item.stem)) != 2:
        raise Unreadable("this stem does not give two pairs of equal angles")
    hits = []
    for text in options(item):
        m = re.fullmatch(r"The lengths of sides ([A-Z]{2}) and ([A-Z]{2})", text)
        # with two pairs of angles equal the triangles are similar, so a length
        # from each fixes the scale; anything else leaves it open
        hits.append(bool(m) and set(m.group(1)) <= first and set(m.group(2)) <= second)
    return settle(item, hits, "only a length from each triangle fixes the scale")


def check_scale_factor(item) -> str:
    if "is greater than the length" in item.stem:
        hits = [(value(t) or 0) > 1 for t in options(item)]
    elif "is less than the length" in item.stem:
        hits = [0 < (value(t) or 0) < 1 for t in options(item)]
    else:
        raise Unreadable("this stem does not say longer or shorter")
    return settle(item, hits, "only one factor moves the sides the stated way")


def check_four_angles(item) -> str:
    m = re.search(r"\((\d+)x " + MINUS + r" (\d+)\)" + DEG, item.stem)
    if m is None:
        raise Unreadable("this stem does not print mx - c")
    a, c = float(m.group(1)), float(m.group(2))
    reach = [(2 * a, -2 * c), (-2 * a, 360 + 2 * c), (0.0, 180.0)]

    def possible(coef, const):
        """A sum of two of the angles, for every x or for one x that makes the
        angles real (the given angle strictly between 0 and 180, not 90)."""
        for p, q in reach:
            if abs(coef - p) < 1e-9:
                if abs(const - q) < 1e-9:
                    return True
                continue
            g = a * (q - const) / (coef - p) - c
            if 1e-9 < g < 180 - 1e-9 and abs(g - 90) > 1e-9:
                return True
        return False
    hits = []
    for text in options(item):
        coef, const = _linear(text.replace(DEG, "").strip("()"))
        hits.append(not possible(coef, const))
    return settle(item, hits, "only one expression is a sum of two of the four at no x")


# ===================================================== the register of checks

CHECKS = {
    "lat.triangle_sum": check_triangle_sum,
    "lat.isosceles": from_marked_unknown,
    "lat.isosceles_possible": check_isosceles_possible,
    "lat.angle_algebra": check_angle_algebra,
    "lat.exterior_angle": check_exterior_angle,
    "lat.isosceles_cross": from_marked_unknown,
    "lat.vertical_isosceles": from_named_angle,
    "lat.crossing_triangles": from_marked_unknown,
    "lat.transversal": check_transversal,
    "lat.transversal_proof": check_transversal_proof,
    "lat.transversal_inequality": check_transversal_inequality,
    "lat.eight_angles": check_eight_angles,
    "lat.parallel_triangle": from_marked_unknown,
    "lat.midsegment_angle": from_named_angle,
    "lat.perp_transversal": from_marked_unknown,
    "lat.two_transversals": check_two_transversals,
    "lat.three_lines_point": from_marked_unknown,
    "lat.three_lines_triangle": from_marked_unknown,
    "lat.big_chain": from_named_angle,
    "lat.similar_angle": check_similar_angle,
    "lat.similar_side": check_similar_side,
    "lat.shadow": check_shadow,
    "lat.parallel_segments": check_parallel_segments,
    "lat.ratio_match": check_ratio_match,
    "lat.similar_needed": check_similar_needed,
    "lat.similar_sufficient": check_similar_sufficient,
    "lat.vertical_similar": check_vertical_similar,
    "lat.altitude_legs": check_altitude_legs,
    "lat.geometric_mean": check_geometric_mean,
    "lat.parallel_cut_area": check_parallel_cut_area,
    "lat.area_range": check_area_range,
    # the story siblings print the known height, its shadow and the second shadow
    # in that order, as the parent does
    "lat.shadow_alt1": check_shadow,
    "lat.shadow_alt2": check_shadow,
    "lat.similar_side_alt1": check_similar_side_story,
    "lat.similar_side_alt2": check_similar_side_story,
    # kinds found in the Bluebook practice tests
    "lat.correspond": check_correspond,
    "lat.vertical_pair": check_vertical_pair,
    "lat.transversal_algebra": check_transversal_algebra,
    "lat.transversal_compare": check_transversal_compare,
    "lat.angle_possible": check_angle_possible,
    "lat.parallel_cut_ratio": check_parallel_cut_ratio,
    "lat.parallel_right_angle": check_parallel_right_angle,
    "lat.parallel_sum_grid": check_parallel_sum_grid,
    "lat.coordinate_similar": check_coordinate_similar,
    "lat.congruent_sufficient": check_congruent_sufficient,
    "lat.scale_factor": check_scale_factor,
    "lat.triangle_marked": from_marked_unknown,
    "lat.four_angles": check_four_angles,
    # meeting 2026-12-07, task 5: the corrected siblings
    "lat.similar_angle_alt1": check_similar_angle,
    "lat.three_lines_point_alt1": from_marked_unknown,
    "lat.similar_needed_alt1": check_similar_needed_counts,
    "lat.angle_possible_alt1": check_angle_possible_acute,
    "lat.isosceles_cross_alt1": from_marked_unknown,
    "lat.transversal_algebra_alt1": check_transversal_algebra,
    "lat.shadow_alt3": check_shadow,
    "lat.shadow_alt4": check_shadow,
    "lat.similar_sufficient_alt1": check_similar_sufficient_strict,
    "lat.shadow_alt5": check_shadow,
    "lat.isosceles_alt1": from_marked_unknown,
    "lat.perp_transversal_alt1": from_marked_unknown,
}


# ================================================================= selftest

def _swap(item, i: int, text: str):
    ch = list(item.choices)
    ch[i] = text
    return replace(item, choices=ch)


def _not_key(item) -> int:
    return next(i for i in range(4) if "ABCD"[i] != item.answer)


def _second_answer():
    """Two options that are both the angle the figure draws."""
    it = generate("lat.isosceles", 3)
    return _swap(it, _not_key(it), keyed(it) + " ")


def _moved_key():
    it = generate("lat.triangle_sum", 5)
    while it.fmt != "mcq":
        it = generate("lat.triangle_sum", it.seed + 1)
    return replace(it, answer="ABCD"[_not_key(it)])


def _bent_arc():
    """A real arc, at the right vertex, drawn a size its label does not say.

    This is the shape the whole exercise is about: the picture still parses,
    the vertex is still a vertex, and only the angle is wrong.
    """
    it = generate("lat.transversal", 2)
    fig = Drawn(it.figure)
    mark = next(m for m in fig.marks if m.label and m.label.rstrip(DEG).isdigit())
    raw = next(t for t in ARC.finditer(it.figure)
               if abs(_dist((float(t.group(1)), float(t.group(2))), mark.vertex)
                      - mark.radius) < 0.4)
    v, r = mark.vertex, mark.radius
    d2 = (mark.d2 + 17.0) if (mark.d2 - mark.d1) % 360.0 <= 180.0 \
        else (mark.d2 - 17.0)
    x2 = v[0] + r * math.cos(math.radians(d2))
    y2 = v[1] - r * math.sin(math.radians(d2))
    bent = (f'<path class="ar" d="M{raw.group(1)},{raw.group(2)} A{r},{r} 0 0 0 '
            f'{x2:.1f},{y2:.1f}"/>')
    return replace(it, figure=it.figure.replace(raw.group(0), bent))


def _relabelled_figure():
    """The right answer, printed beside the wrong angle in the picture."""
    it = generate("lat.three_lines_point", 4)
    fig = Drawn(it.figure)
    a, b = [m for m in fig.marks if m.label][:2]
    swapped = it.figure
    la, lb = a.label, b.label
    swapped = swapped.replace(f">{la}<", ">@@<").replace(f">{lb}<", f">{la}<")
    swapped = swapped.replace(">@@<", f">{lb}<")
    return replace(it, figure=swapped)


def _stale_figure():
    """A figure drawn from one draw's parameters under another draw's stem."""
    a = generate("lat.parallel_triangle", 1)
    b = generate("lat.parallel_triangle", 2)
    return replace(a, figure=b.figure)


def _wrong_scale():
    """A length item whose drawing no longer matches the printed lengths."""
    it = generate("lat.vertical_similar", 1)
    m = re.search(r"([A-Z]{2}) = (\d+)", it.stem)
    bad = it.stem.replace(m.group(0), f"{m.group(1)} = {int(m.group(2)) + 7}", 1)
    return replace(it, stem=bad)


def _both_possible():
    it = generate("lat.isosceles_possible", 1)
    a = degrees_in(it.stem)[0]
    return _swap(it, _not_key(it), f"{int(180 - 2 * a) + 3}{DEG}"
                 if 180 - 2 * a + 3 < 180 else f"{int(a) + 1}{DEG}")


def _reachable_sum():
    it = generate("lat.eight_angles", 0)
    m = re.search(r"\((\d+)x " + MINUS + r" (\d+)\)", it.stem)
    a, c = int(m.group(1)), int(m.group(2))
    return _swap(it, "ABCD".index(it.answer), f"{4 * a}x {MINUS} {4 * c:,}")


def _sometimes_reachable():
    """A keyed 2g + 180: never identically a sum, but 270 = 135 + 135 at g = 45."""
    it = generate("lat.four_angles", 0)
    m = re.search(r"\((\d+)x " + MINUS + r" (\d+)\)", it.stem)
    a, c = int(m.group(1)), int(m.group(2))
    const = 180 - 2 * c
    sign = "+" if const >= 0 else MINUS
    return _swap(it, "ABCD".index(it.answer),
                 f"({2 * a}x {sign} {abs(const):,}){DEG}")


def _other_third_angle():
    """Both unknown angles of the second triangle offered: either one settles it."""
    seed = 0
    while True:
        it = generate("lat.similar_needed_alt1", seed)
        if it.params["frame"] == "one":
            break
        seed += 1
    other = next(v for v in it.params["partner"][1:] if v != it.params["ask"])
    return _swap(it, _not_key(it), f"The measure of angle {other}")


def _acute_twice():
    """A second measure strictly inside the acute range."""
    it = generate("lat.angle_possible_alt1", 0)
    a, b = it.params["a"], it.params["b"]
    other = next(v for v in range(90 - a + 1, 90) if v != b)
    return _swap(it, _not_key(it), str(other))


CASES = [("a second option that is also correct", _second_answer),
         ("the key attached to the wrong letter", _moved_key),
         ("an arc bent away from its printed measure", _bent_arc),
         ("two angle labels swapped in the figure", _relabelled_figure),
         ("a figure left over from another draw", _stale_figure),
         ("a printed length the drawing does not use", _wrong_scale),
         ("a fourth possible measure where one must be impossible", _both_possible),
         ("a key that is in fact one of the five reachable sums", _reachable_sum),
         ("a key that is a sum of two angles at one x", _sometimes_reachable),
         ("the other unknown angle offered beside the keyed one", _other_third_angle),
         ("a second measure that keeps the triangle acute", _acute_twice)]


def selftest() -> int:
    """A check nobody has seen fail is worth nothing, so make it fail."""
    bad = 0
    for what, make in CASES:
        try:
            item = make()
        except Exception as exc:                                    # noqa: BLE001
            print(f"  ??  could not build the case {what!r}: "
                  f"{type(exc).__name__}: {exc}")
            bad += 1
            continue
        try:
            CHECKS[item.template](item)
        except (Bad, Unreadable) as exc:
            print(f"  ok  caught {what}: {exc}")
            continue
        print(f" FAIL  {what} was not caught")
        bad += 1
    return bad


# ================================================== the official items too

def check_sources(verbose: bool) -> tuple[int, int]:
    topic = load_topics()[SLUG]
    ok = skipped = 0
    for s in topic.sources:
        item = s.build(random.Random(0))
        fn = CHECKS.get(item.template)
        if fn is None:
            skipped += 1
            continue
        try:
            note = fn(item)
        except Unreadable as exc:
            skipped += 1
            if verbose:
                print(f"  --  {s.id}: not read ({exc})")
            continue
        ok += 1
        if verbose:
            print(f"  ok  {s.id}  {note}")
    return ok, skipped


# =================================================================== driver

def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--draws", type=int, default=300)
    ap.add_argument("--template", default=None)
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        bad = selftest()
        print("selftest:", "every injected defect was caught" if not bad
              else f"{bad} injected defects slipped through")
        return 1 if bad else 0

    names = [args.template] if args.template else list(CHECKS)
    total = unread = 0
    worst = 0
    for name in names:
        read = skip = 0
        reasons: dict[str, int] = {}
        for seed in range(args.draws):
            try:
                item = generate(name, seed)
            except ItemError:
                continue
            try:
                CHECKS[name](item)
                read += 1
            except Unreadable as exc:
                skip += 1
                reasons[str(exc)] = reasons.get(str(exc), 0) + 1
            except Bad as exc:
                print(f"\nFAIL {name} seed {seed}: {exc}\n")
                print(item.pretty())
                return 1
        total += read
        unread += skip
        tail = ""
        if skip:
            top = sorted(reasons.items(), key=lambda kv: -kv[1])[0]
            tail = f"   ({skip} not read, commonest: {top[0]})"
        print(f"  ok  {name:<32} {read:>4} draws checked{tail}")
        worst = max(worst, 1 if read == 0 else 0)
    print(f"\n{total:,} generated items read back; {unread:,} draws this reader "
          f"could not parse")
    print("\nthe official items:")
    ok, skipped = check_sources(args.verbose)
    print(f"  {ok}/{ok + skipped} official items read back and checked")
    if worst:
        print("\nsome template was never read at all")
    return worst


if __name__ == "__main__":
    sys.exit(main())
