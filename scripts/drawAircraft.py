# /// script
# requires-python = ">=3.14"
# dependencies = ["contourpy", "numpy", "scipy"]
# ///
"""Draw the KR-07 aircraft for the Micrografix style and put it in the pages.

One 3D model of the airframe is drawn from four directions (three-quarter, top,
side, front), so every view shows the same aircraft. Each view is drawn into a
depth buffer, then the visible outlines are traced back into SVG paths.

The script rewrites only the aircraft inside these files:
  micrografix/index.html   all four views, and the 3D model that spins
  index.html               the three-quarter view, on plate 05

Colours and line weights are CSS in the pages, not here. The viewBox crops and
dimension lines are in the pages too. If you change the size of the aircraft,
run with --verbose and update them from the printed bounds.

Usage:
  uv run scripts/drawAircraft.py [--dryrun] [--verbose]

Switches:
  --dryrun        Draw everything and say which files would change. Write nothing.
  -v, --verbose   Print the bounds and size of each view.
  -h, --help      Show this help.
"""

import argparse
import json
import re
from collections.abc import Callable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Self

import numpy as np
from contourpy import contour_generator
from numpy.typing import ArrayLike, NDArray
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import distance_transform_edt, gaussian_filter, maximum_filter

type Floats = NDArray[np.float64]
type Ints = NDArray[np.int64]
type Mask = NDArray[np.bool_]
type Json = str | int | float | bool | None | Sequence[Json] | Mapping[str, Json]
type Axes = tuple[Floats, Floats, Floats]

ROOT = Path(__file__).resolve().parent.parent
PAGE = ROOT / "micrografix" / "index.html"
GALLERY = ROOT / "index.html"

# Drawing size in SVG units, and buffer pixels per unit.
WIDTH, HEIGHT, OVERSAMPLE = 1200, 900, 2
PERSPECTIVE_WIDTH = 1060  # width of the aircraft in the three-quarter view
ORTHO_SCALE = 56  # units per metre in the three-view sheets
ORTHO_DISTANCE = 4000.0  # so far away that perspective disappears
EMPTY = 1e9  # depth where there is no aircraft
MIN_PART_PIXELS = 40

LIGHT = np.array([0.35, 0.9, 0.25]) / np.linalg.norm([0.35, 0.9, 0.25])
AROUND = np.linspace(0, 2 * np.pi, 65)
SIDES = (1, -1)  # near side first
CALLSIGN = "07"

# Which selectable area of the page each kind of part belongs to.
AREAS = {
    "canopy": "canopy",
    "pod": "booster",
    "podnozzle": "booster",
    "podbore": "booster",
    "engine": "intake",
    "lip": "intake",
    "duct": "intake",
    "nozzle": "intake",
    "bore": "intake",
    "engineport": "intake",
    "enginedome": "intake",
    "engineslit": "intake",
    "wing": "wing",
    "pylon": "wing",
    "rail": "wing",
    "store": "wing",
    "storefin": "wing",
    "seeker": "wing",
    "motor": "wing",
    "fin": "tail",
}


# --- Camera -------------------------------------------------------------------


@dataclass(slots=True, frozen=True)
class Camera:
    """Angles are in degrees. x is the near side, y is up, z is forward."""

    azimuth: float
    elevation: float
    roll: float
    distance: float
    focal: float = 2050.0
    cx: float = 620.0
    cy: float = 395.0

    @property
    def ortho(self) -> bool:
        return self.distance == ORTHO_DISTANCE

    def axes(self) -> Axes:
        """Unit vectors pointing right, up, and back towards the viewer."""
        a, e = np.radians(self.azimuth), np.radians(self.elevation)
        back = np.array([np.sin(a) * np.cos(e), np.sin(e), np.cos(a) * np.cos(e)])
        right = np.array([np.cos(a), 0, -np.sin(a)])
        return right, np.cross(back, right), back

    def world(self, points: ArrayLike) -> Floats:
        """Bank the aircraft and move it to the centre of the view."""
        p = np.asarray(points, float) + np.array([0, 0, 0.3])
        c, s = np.cos(np.radians(self.roll)), np.sin(np.radians(self.roll))
        x, y, z = p[..., 0], p[..., 1], p[..., 2]
        return np.stack([x * c - y * s, x * s + y * c, z], -1)

    def project(self, points: ArrayLike) -> Floats:
        """Return x and y in SVG units, and depth."""
        right, up, back = self.axes()
        q = self.world(points)
        depth = self.distance - q @ back
        x = self.cx + self.focal * (q @ right) / depth
        y = self.cy - self.focal * (q @ up) / depth
        return np.stack([x, y, depth], -1)

    def fit(self, grids: list[Floats]) -> Self:
        """Scale and centre so that the grids fill the drawing."""
        flat = np.concatenate([self.project(g).reshape(-1, 3)[:, :2] for g in grids])
        low, high = flat.min(0), flat.max(0)
        if self.ortho:
            k = ORTHO_SCALE * self.distance / self.focal
        else:
            k = PERSPECTIVE_WIDTH / (high[0] - low[0])
        mid = (low + high) / 2
        return replace(
            self,
            focal=self.focal * k,
            cx=WIDTH / 2 - (mid[0] - self.cx) * k,
            cy=HEIGHT / 2 - (mid[1] - self.cy) * k,
        )


VIEWS = {
    "q": Camera(17, 9, -16, 24.0),
    "top": Camera(90, 90, 0, ORTHO_DISTANCE),
    "side": Camera(90, 0, 0, ORTHO_DISTANCE),
    "front": Camera(0, 0, 0, ORTHO_DISTANCE),
}


# --- Shapes -------------------------------------------------------------------


class Loft:
    """A tube through cross-sections.

    Each station is: z, centre x, centre y, half width, height up, height down,
    corner exponent (2 is an ellipse, higher is squarer), rake.
    """

    def __init__(self, stations: Sequence[tuple[float, ...]]) -> None:
        table = np.array(sorted(stations), float)
        self.stations = table
        self.start = float(table[0, 0])
        self.end = float(table[-1, 0])
        self.sections = PchipInterpolator(table[:, 0], table[:, 1:])

    def at(self, angle: ArrayLike, z: ArrayLike) -> Floats:
        t, along = np.asarray(angle, float), np.asarray(z, float)
        v = self.sections(along)
        c, s, power = np.cos(t), np.sin(t), 2 / v[..., 5]
        dy = np.where(s > 0, v[..., 3], v[..., 4]) * np.sign(s) * np.abs(s) ** power
        x = v[..., 0] + v[..., 2] * np.sign(c) * np.abs(c) ** power
        return np.stack(
            np.broadcast_arrays(x, v[..., 1] + dy, along + v[..., 6] * dy), -1
        )

    def grid(self, rows: int) -> Floats:
        return self.at(
            AROUND[None, :], np.linspace(self.start, self.end, rows)[:, None]
        )

    def section(self, z: float) -> Floats:
        return self.at(AROUND, np.full(len(AROUND), z))


def cap(ring: Floats) -> Floats:
    """Close the end of a tube with a disc."""
    centre = ring.mean(0)
    return np.stack([centre + (ring - centre) * k for k in np.linspace(0, 1, 8)])


class Surface:
    """A wing or fin. Root and tip are each a leading and a trailing edge point."""

    def __init__(
        self,
        root: tuple[ArrayLike, ArrayLike],
        tip: tuple[ArrayLike, ArrayLike],
        thickness: ArrayLike,
    ) -> None:
        self.corners = np.array([*root, *tip], float)
        self.thickness = np.asarray(thickness, float)

    def __call__(
        self, span: ArrayLike, chord: ArrayLike, side: ArrayLike = 1
    ) -> Floats:
        s = np.asarray(span, float)[..., None]
        c = np.asarray(chord, float)[..., None]
        r0, r1, t0, t1 = self.corners
        lead, trail = r0 + (t0 - r0) * s, r1 + (t1 - r1) * s
        profile = (1 - 0.62 * s) * np.sqrt(np.clip(c, 0, 1)) * (1 - c) * 2.6
        thick = np.asarray(side, float) * self.thickness * profile
        return lead + (trail - lead) * c + thick


@dataclass(slots=True, frozen=True)
class Trim:
    """Red paint between two positions along x (either side), y or z."""

    axis: int
    low: float
    high: float

    def covers(self, points: Floats) -> Mask:
        value = np.abs(points[..., 0]) if self.axis == 0 else points[..., self.axis]
        return (value > self.low) & (value < self.high)


@dataclass(slots=True, frozen=True)
class Part:
    name: str  # "kind" or "kind:which"
    grid: Floats
    fill: str  # CSS class in the pages: ja skin, jk duct, jd metal, jg glass
    trim: Trim | None = None
    shape: Loft | Surface | None = None  # what the grid was made from, if anything
    cap: float | None = None  # set for a disc that closes the shape at this z

    @property
    def kind(self) -> str:
        return self.name.split(":")[0]


type Path = tuple[Loft | Surface, tuple[float, float], tuple[float, float], int]


@dataclass(slots=True, frozen=True)
class Line:
    style: str
    points: Floats
    path: Path | None = None  # the shape, and the two ends of the line on it


@dataclass(slots=True)
class Airframe:
    parts: list[Part] = field(default_factory=list)
    lines: list[Line] = field(default_factory=list)

    def add(self, name: str, grid: Floats) -> None:
        self.parts.append(Part(name, grid, "ja"))

    def add_loft(
        self,
        name: str,
        loft: Loft,
        rows: int,
        fill: str = "ja",
        trim: Trim | None = None,
    ) -> None:
        """The aft end is always closed, so that nothing shows inside from behind."""
        self.parts.append(Part(name, loft.grid(rows), fill, trim, loft))
        self.add_cap(name, loft, loft.start, fill)

    def add_cap(self, name: str, loft: Loft, z: float, fill: str) -> None:
        self.parts.append(Part(name, cap(loft.section(z)), fill, None, loft, z))

    def add_surface(
        self, name: str, surface: Surface, trim: Trim | None = None
    ) -> None:
        chord = (1 - np.cos(np.linspace(0, np.pi, 41))) / 2
        loop = np.r_[chord, chord[::-1][1:]]
        side = np.r_[np.ones(41), -np.ones(40)]
        shape = (60, 81)
        span = np.broadcast_to(np.linspace(0, 1, 60)[:, None], shape)
        grid = surface(span, np.broadcast_to(loop, shape), side[None, :, None])
        self.parts.append(Part(name, grid, "ja", trim, surface))
        self.parts.append(Part(name, cap(grid[-1]), "ja", trim))

    def add_nozzle(self, name: str, bore: str, wall: Loft, throat: float) -> None:
        """A nozzle with a wall, a rim and a dark bore that narrows to the throat."""
        self.parts.append(Part(name, wall.grid(20), "jd", None, wall))
        z, x, y, radius = (float(v) for v in wall.stations[0, :4])
        front = float(wall.end) - 0.05  # clear of the bulkhead it is fixed to
        inside = Loft(
            [
                (z, x, y, *[radius - 0.035] * 3, 2, 0),
                (front, x, float(wall.stations[-1, 2]), *[throat] * 3, 2, 0),
            ]
        )
        rim = np.stack([wall.section(z), inside.section(z)])
        self.parts.append(Part(name, rim, "jd"))
        self.parts.append(Part(bore, inside.grid(20), "jk", None, inside))
        self.add_cap(bore, inside, front, "jk")

    def add_port(self, name: str, loft: Loft, angle: float, z: float) -> None:
        """A thruster port, flush with the skin."""
        turn = np.radians(1)
        at = loft.at(np.radians(angle), z)
        around = loft.at(np.radians(angle) + turn, z) - at
        around /= np.linalg.norm(around)
        ahead = loft.at(np.radians(angle), z + 0.05) - at
        ahead /= np.linalg.norm(ahead)
        out = np.cross(around, ahead)
        out *= np.sign(out @ (at - loft.section(z).mean(0)))
        turns = np.linspace(0, 2 * np.pi, 13)[:, None]  # small, so few will do
        circle = np.cos(turns) * around + np.sin(turns) * ahead
        self.parts.append(Part(name, cap(at + 0.012 * out + 0.06 * circle), "jk"))

    def add_dome(
        self, kind: str, at: tuple[float, float, float], up: int, lean: float
    ) -> None:
        """A defence turret: only a low dome shows, with a slit for the beam."""
        side = int(np.sign(at[0]))
        base, wide, high = np.array(at), 0.17, 0.14
        rise = np.linspace(0, np.pi / 2, 5)[:, None]
        turns = np.linspace(0, 2 * np.pi, 21)[None, :]

        def on_dome(climb: Floats, turn: Floats) -> Floats:
            x, z = np.cos(climb) * np.cos(turn), np.cos(climb) * np.sin(turn)
            y = np.broadcast_to(np.sin(climb), x.shape)
            tilt = -lean * side * x * wide  # follow the slope of the skin
            return base + np.stack([x * wide, up * y * high + tilt, z * wide], -1)

        self.parts.append(Part(f"{kind}dome:{side}", on_dome(rise, turns), "jd"))
        ring = on_dome(np.zeros(65), AROUND)
        self.line(base + (ring - base) * 1.25, "lp")
        ahead = np.pi / 2 - 0.6 * side  # forward and outward
        slit = on_dome(
            np.linspace(0.05, 1.25, 4)[:, None], ahead + np.array([[-0.24, 0.24]])
        )
        self.parts.append(Part(f"{kind}slit:{side}", base + (slit - base) * 1.06, "jk"))

    # Line classes: lp panel line, lv rivets, lm heavier detail.
    def line(
        self, points: ArrayLike, style: str = "lp", path: Path | None = None
    ) -> None:
        self.lines.append(Line(style, np.asarray(points, float), path))

    def ring(
        self, loft: Loft, z: float, a: float = 0, b: float = 360, style: str = "lp"
    ) -> None:
        angles = np.linspace(np.radians(a), np.radians(b), 90)
        self.line(loft.at(angles, np.full(90, z)), style, (loft, (a, z), (b, z), 1))

    def along(
        self, loft: Loft, angle: float, z0: float, z1: float, style: str = "lp"
    ) -> None:
        points = loft.at(np.full(90, np.radians(angle)), np.linspace(z0, z1, 90))
        self.line(points, style, (loft, (angle, z0), (angle, z1), 1))

    def panel(self, loft: Loft, a: float, b: float, z0: float, z1: float) -> None:
        """An access panel with a row of rivets inside its edge."""
        turn, gap = 4.5 * np.sign(b - a), 0.09
        for style, a0, a1, y0, y1 in (
            ("lp", a, b, z0, z1),
            ("lv", a + turn, b - turn, z0 + gap, z1 - gap),
        ):
            self.ring(loft, y0, a0, a1, style)
            self.ring(loft, y1, a0, a1, style)
            self.along(loft, a0, y0, y1, style)
            self.along(loft, a1, y0, y1, style)

    def seam(
        self,
        surface: Surface,
        start: tuple[float, float],
        end: tuple[float, float],
        side: int = 1,
        style: str = "lp",
    ) -> None:
        """A straight line on a flying surface, from (span, chord) to (span, chord)."""
        k = np.linspace(0, 1, 80)
        span = start[0] + (end[0] - start[0]) * k
        chord = start[1] + (end[1] - start[1]) * k
        self.line(surface(span, chord, side), style, (surface, start, end, side))


# --- The aircraft -------------------------------------------------------------


def draw_fuselage(craft: Airframe) -> Loft:
    body = Loft(
        [
            (8.3, 0, -0.30, 0.02, 0.02, 0.02, 2, 0),
            (8.0, 0, -0.29, 0.10, 0.09, 0.09, 2, 0),
            (7.2, 0, -0.24, 0.26, 0.23, 0.22, 2.1, 0),
            (6, 0, -0.16, 0.43, 0.38, 0.36, 2.2, 0),
            (4.6, 0, -0.08, 0.57, 0.50, 0.47, 2.4, 0),
            (3, 0, -0.02, 0.66, 0.58, 0.55, 2.6, 0),
            (1, 0, 0, 0.72, 0.60, 0.56, 2.7, 0),
            (-1.5, 0, 0.02, 0.72, 0.56, 0.5, 2.6, 0),
            (-4.5, 0, 0.03, 0.55, 0.42, 0.4, 2.4, 0),
            (-6.6, 0, 0.02, 0.22, 0.2, 0.2, 2.2, 0),
        ]
    )
    craft.add_loft(
        "fuselage",
        body,
        200,
        trim=Trim(2, 5.3, 5.55),
    )
    craft.ring(body, 7.0, style="lv")
    craft.ring(body, 3.3, -90, 28, "lv")
    craft.ring(body, 1.25, -90, 60, "lv")
    for z in (7.1, 5.55, 5.3):
        craft.ring(body, z)
    craft.ring(body, 1.15, -90, 60)
    craft.ring(body, 3.4, -90, 28)
    craft.along(body, -22, 1.15, 5.3)
    craft.along(body, -22, 5.55, 7.1)

    # Fins do nothing in orbit, so thrusters at both ends turn the aircraft.
    for angle in (0, 90, 180, 270):
        for z in (6.75, 6.55):
            craft.add_port(f"port:{angle}:{z}", body, angle, z)

    canopy = Loft(
        [
            (5.35, 0, 0.22, 0.03, 0.03, 0.1, 2, 0),
            (5.0, 0, 0.24, 0.2, 0.17, 0.1, 2, 0),
            (4.3, 0, 0.28, 0.38, 0.47, 0.1, 2.1, 0),
            (3.4, 0, 0.32, 0.45, 0.66, 0.1, 2.1, 0),
            (2.4, 0, 0.33, 0.45, 0.66, 0.1, 2.1, 0),
            (1.5, 0, 0.33, 0.43, 0.55, 0.1, 2.1, 0),
        ]
    )
    craft.add_loft("canopy", canopy, 90, "jg")
    craft.ring(canopy, 4.35, 0, 180, "lm")
    craft.ring(canopy, 2.75, 0, 180, "lm")

    spine = Loft(
        [
            (1.5, 0, 0.33, 0.43, 0.55, 0.2, 2.1, 0),
            (0.3, 0, 0.33, 0.42, 0.43, 0.2, 2.3, 0),
            (-2.5, 0, 0.3, 0.36, 0.34, 0.2, 2.4, 0),
            (-6.2, 0, 0.15, 0.12, 0.12, 0.1, 2.2, 0),
        ]
    )
    craft.add_loft("spine", spine, 90)
    for z in (-5.5, -5.7):  # with the ports under the engines, these pitch the tail
        craft.add_port(f"port:tail:{z}", spine, 90, z)
    craft.ring(spine, 0.55, 0, 180)
    craft.along(spine, 62, -5, 0.55)

    # The wing glove: the flat body that carries the wing pivots and the engines.
    glove = Loft(
        [
            (4.0, 0, -0.02, 0.50, 0.03, 0.03, 2, 0),
            (2.8, 0, -0.02, 0.98, 0.09, 0.09, 2, 0),
            (1.7, 0, -0.02, 1.75, 0.17, 0.17, 2.2, 0),
            (0.6, 0, -0.02, 2.22, 0.25, 0.24, 2.4, 0),
            (-1.2, 0, -0.02, 2.36, 0.29, 0.27, 2.6, 0),
            (-3.6, 0, -0.02, 2.34, 0.29, 0.27, 2.6, 0),
            (-5, 0, -0.02, 2.1, 0.24, 0.24, 2.6, 0),
            (-6.7, 0, -0.02, 1.95, 0.10, 0.12, 2.6, 0),
        ]
    )
    craft.add_loft("glove", glove, 160)
    craft.ring(glove, -0.47, 0, 60, "lv")
    craft.ring(glove, -4.23, 0, 60, "lv")
    craft.ring(glove, -0.35, 0, 60)
    craft.ring(glove, -4.35, 0, 60)
    craft.along(glove, 24, -4.35, -0.35)
    return body


def draw_engine(craft: Airframe, side: int) -> Loft:
    """A raked rectangular intake, a gap to the fuselage, and a round nozzle."""
    x, rake = 1.62 * side, 0.42
    stations = [
        (1.7, x, -0.98, 0.60, 0.56, 0.58, 5, rake),
        (1.2, x, -0.98, 0.64, 0.60, 0.62, 5, rake),
        (0, x, -0.98, 0.66, 0.63, 0.66, 4.4, 0.1),
        (-2, x, -0.93, 0.68, 0.63, 0.68, 3.6, 0),
        (-5, x, -0.82, 0.66, 0.62, 0.64, 2.8, 0),
        (-6.9, x, -0.74, 0.56, 0.56, 0.56, 2.1, 0),
    ]
    engine = Loft(stations)
    craft.add_loft(f"engine:{side}", engine, 150)

    wall = 0.055
    inner = Loft(
        [
            (z, a, b, w - wall, u - wall, d - wall, n, r)
            for z, a, b, w, u, d, n, r in stations[:4]
        ]
    )
    craft.add(f"lip:{side}", np.stack([engine.section(1.7), inner.section(1.7)]))
    duct = Loft(
        [
            (1.7, x, -0.98, 0.545, 0.505, 0.525, 5, rake),
            (0.2, x, -0.92, 0.46, 0.44, 0.44, 3, 0.1),
            (-1.2, x, -0.84, 0.42, 0.42, 0.42, 2, 0),
        ]
    )
    craft.add_loft(f"duct:{side}", duct, 50, "jk")
    diverter = Loft(
        [
            (1.55, 0.86 * side, -0.62, 0.02, 0.05, 0.05, 2, 0),
            (1.1, 0.92 * side, -0.62, 0.14, 0.2, 0.22, 3, 0),
            (-1.5, 0.92 * side, -0.6, 0.2, 0.3, 0.34, 3, 0),
            (-4.2, 0.92 * side, -0.48, 0.2, 0.22, 0.22, 3, 0),
            (-5.6, 1.05 * side, -0.4, 0.03, 0.05, 0.05, 2, 0),
        ]
    )
    craft.add_loft(f"engine:{side}", diverter, 40)

    for z in (0.85, -1.8, -4.2, -6.0):
        craft.ring(engine, z, style="lv")
    for z in (0.95, -1.7, -4.3, -6.1):
        craft.ring(engine, z)
    craft.panel(engine, *((-24, 20) if side > 0 else (160, 204)), -3.9, -2.1)
    craft.along(engine, -40 if side > 0 else 220, -6.1, 0.95)

    nozzle = Loft(
        [
            (-6.9, x, -0.74, 0.5, 0.5, 0.5, 2, 0),
            (-7.9, x, -0.72, 0.38, 0.38, 0.38, 2, 0),
        ]
    )
    craft.add_nozzle(f"nozzle:{side}", f"bore:{side}", nozzle, 0.3)
    for angle in (0 if side > 0 else 180, 270):
        for z in (-6.35, -6.55):
            craft.add_port(f"engineport:{side}:{angle}:{z}", engine, angle, z)
    for angle in range(0, 360, 24):
        craft.along(nozzle, angle, -7.9, -6.9)
    return engine


def draw_wing(craft: Airframe, side: int) -> Surface:
    """A swing wing, part swept, with its pivot inside the glove, and its missiles."""
    wing = Surface(
        ((1.7 * side, 0, -0.75), (1.7 * side, 0, -3.75)),
        ((7.1 * side, 0.02, -4.35), (7.1 * side, 0.02, -5.75)),
        (0, 0.105, 0),
    )
    craft.add_surface(
        f"wing:{side}",
        wing,
        trim=Trim(0, 6.05, 6.4),
    )
    # Slat, then the flap and aileron.
    craft.seam(wing, (0.12, 0.13), (0.97, 0.13))
    craft.seam(wing, (0.12, 0), (0.12, 0.13))
    craft.seam(wing, (0.14, 0.74), (0.55, 0.74))
    craft.seam(wing, (0.57, 0.74), (0.93, 0.74))
    for span in (0.14, 0.55, 0.57, 0.93):
        craft.seam(wing, (span, 0.74), (span, 1))
    craft.seam(wing, (0.34, 0.13), (0.34, 0.74))
    craft.seam(wing, (0.14, 0.42), (0.34, 0.42))
    craft.seam(wing, (0.75, 0.13), (0.75, 0.74))
    for chord in (0.17, 0.38, 0.46, 0.70):
        craft.seam(wing, (0.14, chord), (0.93, chord), style="lv")
    for span in (0.36, 0.77):
        craft.seam(wing, (span, 0.13), (span, 0.74), style="lv")
    draw_stores(craft, wing, side)
    pivot = [
        wing(0.13 + 0.055 * np.cos(t) * 0.62, 0.40 + 0.055 * np.sin(t) * 2.1, 1)
        for t in AROUND
    ]
    craft.line(np.stack(pivot), "lm")
    return wing


def draw_missile(
    craft: Airframe, name: str, at: tuple[float, float, float], size: float, wide: float
) -> None:
    """A guided missile: dark seeker, four small wings, four tail fins, one motor."""
    x, y, z = at  # the middle of the missile
    nose, shoulder, tail = z + size / 2, z + size / 2 - 4 * wide, z - size / 2
    dome = [(0, 0.12), (0.25, 0.42), (0.7, 0.68), (1.5, 0.9)]
    seeker = Loft(
        [(nose - back * wide, x, y, *[k * wide] * 3, 2, 0) for back, k in dome]
    )
    body = Loft(
        [
            (nose - 1.5 * wide, x, y, *[0.9 * wide] * 3, 2, 0),
            (shoulder, x, y, *[wide] * 3, 2, 0),
            (tail, x, y, *[wide] * 3, 2, 0),
        ]
    )
    craft.add_loft(f"seeker:{name}", seeker, 14, "jd")
    craft.parts.append(
        Part(
            f"store:{name}",
            body.grid(40),
            "ja",
            Trim(2, shoulder - 2.2 * wide, shoulder - 1.2 * wide),
            body,
        )
    )
    craft.add_cap(f"motor:{name}", body, tail, "jk")
    craft.ring(body, shoulder)
    craft.ring(body, z - size * 0.12)
    # Each set of fins: where the root starts, root chord, tip chord, reach.
    for lead, root, tip, reach in (
        (z + size * 0.17, 3.2 * wide, 0.8 * wide, 1.3 * wide),
        (tail + 2.9 * wide, 2.6 * wide, 1.5 * wide, 1.6 * wide),
    ):
        # Opposite fins are one plate that runs through the body.
        for angle in (45, 135):
            out = np.array([np.cos(np.radians(angle)), np.sin(np.radians(angle)), 0])
            rows = []
            for away, back, chord in (
                (-0.9 * wide - reach, root - tip, tip),
                (-0.9 * wide, 0, root),
                (0.9 * wide, 0, root),
                (0.9 * wide + reach, root - tip, tip),
            ):
                front = np.array([x, y, lead - back]) + out * away
                rows.append([front, front - [0, 0, chord]])
            craft.add(f"storefin:{name}", np.array(rows))


def draw_stores(craft: Airframe, wing: Surface, side: int) -> None:
    """Under each wing a long missile and a pair of short ones. One on the tip."""
    for span, drop in ((0.30, 0.24), (0.56, 0.2)):
        lead, trail = wing(span, 0, 1), wing(span, 1, 1)
        x, z = float(lead[0]), float((lead[2] + trail[2]) / 2 + 0.35)
        pylon = Loft(
            [
                (z - 0.9, x, -0.2, 0.03, 0.16, drop - 0.06, 2.4, 0),
                (z - 0.55, x, -0.2, 0.06, 0.2, drop, 2.6, 0),
                (z + 0.4, x, -0.2, 0.06, 0.2, drop, 2.6, 0),
                (z + 0.8, x, -0.2, 0.03, 0.12, drop - 0.06, 2.4, 0),
            ]
        )
        craft.add_loft(f"pylon:{side}:{span}", pylon, 30)
        if span < 0.5:
            draw_missile(craft, f"{side}:long", (x, -0.6, z), 3.7, 0.16)
            continue
        beam = Loft(
            [
                (z - 0.75, x, -0.43, 0.12, 0.04, 0.04, 4, 0),
                (z - 0.6, x, -0.43, 0.19, 0.06, 0.06, 4, 0),
                (z + 0.5, x, -0.43, 0.19, 0.06, 0.06, 4, 0),
                (z + 0.7, x, -0.43, 0.12, 0.04, 0.04, 4, 0),
            ]
        )
        craft.add_loft(f"rail:{side}:pair", beam, 24)
        for name, off in (("inner", -0.29), ("outer", 0.29)):
            draw_missile(craft, f"{side}:{name}", (x + off * side, -0.5, z), 2.7, 0.095)

    x = 7.13 * side
    rail = Loft(
        [
            (-5.95, x, 0.02, 0.03, 0.03, 0.03, 4, 0),
            (-5.75, x, 0.02, 0.06, 0.06, 0.06, 4, 0),
            (-4.25, x, 0.02, 0.06, 0.06, 0.06, 4, 0),
            (-4.0, x, 0.02, 0.03, 0.03, 0.03, 4, 0),
        ]
    )
    craft.add_loft(f"rail:{side}:tip", rail, 24)
    draw_missile(craft, f"{side}:tip", (7.28 * side, 0.02, -4.75), 2.7, 0.095)


def draw_fin(craft: Airframe, side: int) -> Surface:
    """An outward-canted tail fin."""
    fin = Surface(
        ((1.72 * side, 0.05, -4.0), (1.72 * side, 0.05, -6.55)),
        ((2.55 * side, 2.25, -6.0), (2.55 * side, 2.25, -7.15)),
        (0.075, -0.028 * side, 0),
    )
    craft.add_surface(f"fin:{side}", fin, trim=Trim(1, 1.72, 9))
    for face in SIDES:
        craft.seam(fin, (0.06, 0.1), (0.06, 0.95), face, "lv")
        craft.seam(fin, (0.12, 0.64), (0.75, 0.64), face, "lv")
        craft.seam(fin, (0.71, 0.05), (0.71, 0.95), face, "lv")
    for face in SIDES:
        craft.seam(fin, (0.12, 0.68), (0.75, 0.68), face)
        craft.seam(fin, (0.12, 0.68), (0.12, 1), face)
        craft.seam(fin, (0.75, 0), (0.75, 1), face)
        craft.seam(fin, (0.2, 0.12), (0.75, 0.12), face)
    return fin


def draw_booster(craft: Airframe, side: int) -> Loft:
    """A dorsal booster, seated on the glove between the spine and the fin.

    It narrows beside the fin, and its nozzle ends level with the engine nozzles.
    That is behind the fin and the deck, so the exhaust can't touch either.
    """
    x = 1.12 * side
    pod = Loft(
        [
            (1.9, x, 0.52, 0.03, 0.03, 0.03, 2, 0),
            (1.75, x, 0.53, 0.17, 0.13, 0.14, 2.2, 0),
            (1.35, x, 0.58, 0.35, 0.27, 0.26, 2.8, 0),
            (0.8, x, 0.66, 0.50, 0.38, 0.38, 3.4, 0),
            (0.1, x, 0.72, 0.57, 0.44, 0.46, 4, 0),
            (-3.4, x, 0.72, 0.57, 0.44, 0.48, 4, 0),
            (-4.6, x, 0.70, 0.50, 0.42, 0.48, 3.8, 0),
            (-5.8, x, 0.66, 0.48, 0.41, 0.50, 3.4, 0),
            (-6.5, x, 0.63, 0.45, 0.39, 0.45, 2.8, 0),
            (-7.0, x, 0.62, 0.36, 0.33, 0.34, 2.3, 0),
        ]
    )
    craft.add_loft(f"pod:{side}", pod, 160)
    craft.ring(pod, 1.2)
    for z in (1.1, 0, -1.36, -1.54, -3.91, -4.09, -6.0):
        craft.ring(pod, z, style="lv")
    for z in (0.1, -1.45, -4.0, -6.1):
        craft.ring(pod, z)
    craft.panel(pod, 62, 118, -1.2, -0.15)
    craft.panel(pod, 62, 118, -3.75, -2.7)
    craft.panel(pod, 62, 118, -5.75, -4.35)
    # The rear latch, ahead of the fin so that a hand can reach it.
    craft.panel(pod, *((-26, 26) if side > 0 else (154, 206)), -3.75, -2.7)
    nozzle = Loft(
        [
            (z, x, 0.62, radius, radius, radius, 2, 0)
            for z, radius in ((-7.0, 0.2), (-7.25, 0.29), (-7.55, 0.35), (-7.9, 0.39))
        ]
    )
    craft.add_nozzle(f"podnozzle:{side}", f"podbore:{side}", nozzle, 0.1)
    for z in (-7.25, -7.55):
        craft.ring(nozzle, z)
    return pod


def draw_details(craft: Airframe) -> None:
    """The lasers, two blade aerials and the nose probe."""
    # The main laser lies along the keel, next to the engines that power it and close
    # to the centre of mass. Its window is raked like the intakes and clears the nose.
    rake = 0.42
    keel = Loft(
        [
            (2.9, 0, -0.86, 0.30, 0.34, 0.24, 4, rake),
            (2.2, 0, -0.84, 0.37, 0.36, 0.29, 4, rake),
            (0.5, 0, -0.80, 0.42, 0.36, 0.34, 4, 0.1),
            (-2.5, 0, -0.72, 0.40, 0.34, 0.32, 3.6, 0),
            (-5.2, 0, -0.42, 0.14, 0.2, 0.1, 2.4, 0),
        ]
    )
    craft.add_loft("keel", keel, 120)
    recess = Loft(
        [
            (2.9, 0, -0.86, 0.25, 0.24, 0.19, 4, rake),
            (2.8, 0, -0.86, 0.25, 0.24, 0.19, 4, rake),
        ]
    )
    craft.add("keel", np.stack([keel.section(2.9), recess.section(2.9)]))
    craft.add_loft("recess", recess, 4, "jk")
    craft.add_cap("window", recess, 2.84, "jg")
    craft.ring(keel, 2.1, 180, 360)
    craft.ring(keel, 0.4, 180, 360)
    for slat in np.linspace(-1.9, 0.1, 11):  # radiator, facing open space
        craft.ring(keel, float(slat), 215, 325)

    # Four small defence lasers. One pair looks up and one looks down, and between
    # them they see in every direction.
    for side in SIDES:
        craft.add_dome("", (1.98 * side, 0.15, -0.15), 1, 0.55)
        craft.add_dome("engine", (1.62 * side, -1.52, -3.4), -1, 0)

    for z, y, height in ((-1.0, 0.72, 0.42), (-3.6, 0.58, 0.36)):
        blade = Surface(
            ((0, y - 0.1, z), (0, y - 0.1, z - 0.55)),
            ((0, y + height, z - 0.42), (0, y + height, z - 0.68)),
            (0.03, 0, 0),
        )
        craft.add_surface(f"blade:{z}", blade)
    craft.line([[0, -0.30, 8.3], [0, -0.31, 9.1]], "la")  # the probe, in clear air


@dataclass(slots=True, frozen=True)
class Anchors:
    """The surfaces that carry markings."""

    body: Loft
    engines: list[Loft]
    booster: Loft
    fin: Surface
    far_fin: Surface
    near_wing: Surface
    far_wing: Surface


def build_aircraft() -> tuple[Airframe, Anchors]:
    craft = Airframe()
    body = draw_fuselage(craft)
    engines, wings, fins, boosters = [], [], [], []
    for side in SIDES:
        engines.append(draw_engine(craft, side))
        wings.append(draw_wing(craft, side))
        fins.append(draw_fin(craft, side))
        boosters.append(draw_booster(craft, side))
    draw_details(craft)
    return craft, Anchors(
        body, engines, boosters[0], fins[0], fins[1], wings[0], wings[1]
    )


# --- Depth buffer -------------------------------------------------------------


@dataclass(slots=True, frozen=True)
class Raster:
    names: list[str]
    parts: dict[str, Part]  # the first part of each name
    depth: Floats
    owner: Ints  # index into names, or -1
    position: Floats  # model coordinates of what each pixel shows
    light: Floats

    def showing(self, test: Callable[[Part], bool]) -> Mask:
        return np.isin(
            self.owner, [i for i, n in enumerate(self.names) if test(self.parts[n])]
        )

    def kinds(self, *kinds: str) -> Mask:
        return self.showing(lambda part: part.kind in kinds)


def rasterise(craft: Airframe, camera: Camera) -> Raster:
    w, h = WIDTH * OVERSAMPLE, HEIGHT * OVERSAMPLE
    depth = np.full((h, w), EMPTY)
    owner = np.full((h, w), -1)
    normal, position = np.zeros((h, w, 3)), np.zeros((h, w, 3))
    parts: dict[str, Part] = {}
    for part in craft.parts:
        parts.setdefault(part.name, part)
    names = list(parts)

    for part in craft.parts:
        index = names.index(part.name)
        screen = camera.project(part.grid)
        screen[..., :2] *= OVERSAMPLE
        world = camera.world(part.grid)
        facing = np.cross(np.gradient(world, axis=0), np.gradient(world, axis=1))
        facing /= np.linalg.norm(facing, axis=-1, keepdims=True) + 1e-12
        rows, columns = part.grid.shape[:2]
        for u in range(rows - 1):
            for v in range(columns - 1):
                corners = (u, v), (u + 1, v), (u + 1, v + 1), (u, v + 1)
                for tri in (
                    (corners[0], corners[1], corners[2]),
                    (corners[0], corners[2], corners[3]),
                ):
                    a, b, c = (screen[t] for t in tri)
                    area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
                    if abs(area) < 1e-6:
                        continue
                    x0 = int(max(0, min(a[0], b[0], c[0])))
                    x1 = int(min(w - 1, max(a[0], b[0], c[0]))) + 1
                    y0 = int(max(0, min(a[1], b[1], c[1])))
                    y1 = int(min(h - 1, max(a[1], b[1], c[1]))) + 1
                    if x0 >= x1 or y0 >= y1:
                        continue
                    x = np.arange(x0, x1) + 0.5
                    y = (np.arange(y0, y1) + 0.5)[:, None]
                    k1 = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
                    k2 = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
                    k3 = 1 - k1 - k2
                    z = k1 * a[2] + k2 * b[2] + k3 * c[2]
                    box = (slice(y0, y1), slice(x0, x1))
                    hit = (
                        (k1 >= -1e-6) & (k2 >= -1e-6) & (k3 >= -1e-6) & (z < depth[box])
                    )
                    if not hit.any():
                        continue
                    depth[box][hit] = z[hit]
                    owner[box][hit] = index
                    weights = k1[..., None], k2[..., None], k3[..., None]
                    for source, target in ((facing, normal), (part.grid, position)):
                        blend = sum(
                            k * source[t] for k, t in zip(weights, tri, strict=True)
                        )
                        target[box][hit] = np.asarray(blend)[hit]

    # Turn every normal towards the viewer, then light it.
    right, up, back = camera.axes()
    yy, xx = np.mgrid[0:h, 0:w]
    rx = (xx / OVERSAMPLE - camera.cx) / camera.focal
    ry = -(yy / OVERSAMPLE - camera.cy) / camera.focal
    toward = back - rx[..., None] * right - ry[..., None] * up
    normal = np.where(((normal * toward).sum(-1) < 0)[..., None], -normal, normal)
    light = (normal @ LIGHT) / (np.linalg.norm(normal, axis=-1) + 1e-9)
    return Raster(names, parts, depth, owner, position, light)


# --- Tracing ------------------------------------------------------------------


def number(value: float) -> str:
    return f"{value:.1f}".rstrip("0").rstrip(".")


def path_data(points: Floats, *, close: bool = False) -> str:
    return (
        "M"
        + "L".join(f"{number(x)} {number(y)}" for x, y in points)
        + ("z" if close else "")
    )


def simplify(points: Floats, tolerance: float) -> Floats:
    """Douglas-Peucker: drop points closer than the tolerance to the line."""
    if len(points) < 3:
        return points
    keep = np.zeros(len(points), bool)
    keep[[0, -1]] = True
    todo = [(0, len(points) - 1)]
    while todo:
        a, b = todo.pop()
        if b - a < 2:
            continue
        d = points[b] - points[a]
        length = np.hypot(d[0], d[1])
        q = points[a + 1 : b] - points[a]
        if length < 1e-9:
            error = np.hypot(q[:, 0], q[:, 1])
        else:
            error = np.abs(q[:, 0] * d[1] - q[:, 1] * d[0]) / length
        k = int(error.argmax())
        if error[k] > tolerance:
            keep[a + 1 + k] = True
            todo += [(a, a + 1 + k), (a + 1 + k, b)]
    return points[keep]


def trace(
    mask: Mask, tolerance: float = 0.32, min_area: float = 14, blur: float = 1.1
) -> str:
    """Turn a mask into closed SVG subpaths."""
    smooth = np.pad(gaussian_filter(mask.astype(float), blur), 1)
    data = ""
    for loop in contour_generator(z=smooth).lines(0.5):
        points = (np.asarray(loop, float) - 0.5) / OVERSAMPLE
        x, y = points[:, 0], points[:, 1]
        if 0.5 * abs(np.dot(x[:-1], y[1:]) - np.dot(x[1:], y[:-1])) < min_area:
            continue
        half = len(points) // 2
        ends = (
            simplify(points[: half + 1], tolerance),
            simplify(points[half:], tolerance)[1:-1],
        )
        outline = np.concatenate(ends)
        if len(outline) > 2:
            data += path_data(outline, close=True)
    return data


def trace_wear(raster: Raster) -> str:
    """Paint chips on the leading edges."""
    shape = raster.owner.shape
    rng = np.random.default_rng(7)  # fixed, so the same wear is drawn every time
    fine = gaussian_filter(rng.standard_normal(shape), 1.9)
    fine /= fine.std()
    coarse = gaussian_filter(rng.standard_normal(shape), 14)
    coarse /= coarse.std()
    x, y, z = (
        np.abs(raster.position[..., 0]),
        raster.position[..., 1],
        raster.position[..., 2],
    )
    wing, fin, engine = (
        raster.kinds("wing"),
        raster.kinds("fin"),
        raster.kinds("engine"),
    )

    from_edge = np.full(shape, 9.0)
    from_edge[wing] = (-0.75 - 3.6 * (x - 1.7) / 5.4 - z)[wing]
    from_edge[fin] = (-4 - 2 * (y - 0.05) / 2.2 - z)[fin]
    from_edge[engine] = (1.75 - z + 0.42 * (y + 0.98))[engine]
    noise = fine + 0.45 * coarse - 8 * from_edge
    chips = (wing | fin | engine) & (from_edge < 0.14) & (noise > 1.3)

    return trace(chips, 0.35, 1.6, 0.9)


def lift(data: str, raster: Raster) -> list[Json]:
    """Put flat outlines back on the surface they were traced from."""
    # Smoothing can push a point just off the aircraft, so use the nearest pixel on it.
    _, (rows, columns) = distance_transform_edt(raster.owner < 0, return_indices=True)
    loops: list[Json] = []
    for loop in re.findall(r"M(.*?)z", data):
        xy = np.array([pair.split() for pair in loop.split("L")], float) * OVERSAMPLE
        ix, iy = xy.astype(int).T
        loops.append(rounded(raster.position[rows[iy, ix], columns[iy, ix]]))
    return loops


def trace_lines(craft: Airframe, camera: Camera, near: Floats) -> dict[str, str]:
    """Keep the runs of each surface line that nothing hides."""
    h, w = near.shape
    data = {"lp": "", "lv": "", "lm": "", "la": ""}
    for line in craft.lines:
        points = line.points
        length = np.linalg.norm(
            np.diff(camera.project(points)[:, :2], axis=0), axis=1
        ).sum()
        t = np.linspace(0, 1, len(points))
        fine = np.linspace(0, 1, max(2, int(length * 1.5)))
        dense = np.stack([np.interp(fine, t, points[:, j]) for j in range(3)], -1)
        screen = camera.project(dense)
        ix = np.clip((screen[:, 0] * OVERSAMPLE).astype(int), 0, w - 1)
        iy = np.clip((screen[:, 1] * OVERSAMPLE).astype(int), 0, h - 1)
        visible = screen[:, 2] <= near[iy, ix] + 0.012
        edges = np.flatnonzero(np.diff(np.r_[False, visible, False]))
        for start, stop in edges.reshape(-1, 2):
            if stop - start > 8:
                data[line.style] += path_data(simplify(screen[start:stop, :2], 0.22))
    return data


# --- Markings -----------------------------------------------------------------


def text(
    x: float, y: float, size: float, label: str, css: str = "tk", anchor: str = "start"
) -> str:
    return f'<text class="{css}" x="{x}" y="{y}" font-size="{size}" text-anchor="{anchor}">{label}</text>'


def on_loft(
    loft: Loft, angle: float, z: float, turn: float = -14, forward: float = -0.3
) -> Axes:
    """An origin on a tube, with the reading direction and the downward direction."""
    origin = loft.at(np.radians(angle), z)
    ahead = loft.at(np.radians(angle), z + forward)
    below = loft.at(np.radians(angle + turn), z)
    return origin, ahead - origin, below - origin


def on_wing(
    wing: Surface, span: float, chord: float, dspan: float, dchord: float
) -> Axes:
    origin = wing(span, chord, 1)
    return (
        origin,
        wing(span + dspan, chord, 1) - origin,
        wing(span, chord + dchord, 1) - origin,
    )


def on_fin(fin: Surface, span: float, chord: float, side: int = 1) -> Axes:
    origin = fin(span, chord, side)
    along = (fin(span, chord + 0.1, side) - origin) * side
    return origin, along, fin(span - 0.1, chord, side) - origin


@dataclass(slots=True, frozen=True)
class Marking:
    place: Axes
    art: str
    centred: bool = False


def lay_marking(camera: Camera, near: Floats, mark: Marking) -> str:
    """Lay flat art, drawn in units of 0.1 m, on a surface. Empty if it is hidden."""
    origin, ex, ey = mark.place
    ex, ey = ex / np.linalg.norm(ex), ey / np.linalg.norm(ey)
    at = camera.project(origin)[:2]
    a = (camera.project(origin + ex * 0.05)[:2] - at) * 2
    b = (camera.project(origin + ey * 0.05)[:2] - at) * 2
    h, w = near.shape
    if mark.centred:
        probes = origin, origin + ex * 0.2, origin - ex * 0.2
    else:
        probes = origin, origin + ex * 0.12, origin + ey * 0.06
    for probe in probes:
        x, y, z = camera.project(probe)
        ix = int(np.clip(x * OVERSAMPLE, 0, w - 1))
        iy = int(np.clip(y * OVERSAMPLE, 0, h - 1))
        if z > near[iy, ix] + 0.09:
            return ""
    # Too edge-on to read.
    if abs(a[0] * b[1] - a[1] * b[0]) < 0.12 * max(np.hypot(*a), np.hypot(*b)) ** 2:
        return ""
    matrix = (
        " ".join(f"{v:.3f}" for v in (*a, *b)) + f" {number(at[0])} {number(at[1])}"
    )
    return f'<g transform="matrix({matrix})">{mark.art}</g>'


def markings(on: Anchors) -> tuple[list[Marking], list[Marking]]:
    """The markings, and the extra ones that show only when the aircraft turns round."""
    roundel = '<circle r="4.2" class="tl"/><path class="tk" d="M0-3.3 2.8 2.5 0 1.1-2.8 2.5z"/>'
    intake = (
        '<path class="tr" d="M0 2.6 1.5 0 3 2.6z"/>'
        + text(3.7, 1.2, 1.35, "DANGER", "tr")
        + text(3.7, 2.6, 1.35, "JET INTAKE", "tr")
    )
    rescue = '<path class="tr" d="M0 .9 1.3-.2v.65h1.6v.9H1.3V2z"/>' + text(
        3.4, 1.45, 1.25, "RESCUE", "tr"
    )
    booster = (
        text(0, 0.8, 0.95, "KR-0714")
        + text(0, 1.95, 0.8, "TORQUE 240 N·m")
        + text(0, 3, 0.8, "HOIST FIRST", "tr")
    )

    def number_art(size: float, anchor: str = "middle") -> str:
        return text(0, 0, size, CALLSIGN, "tk ts", anchor)

    drawn = [
        Marking(on_wing(on.near_wing, 0.5, 0.44, 0.05, -0.2), roundel, True),
        Marking(on_loft(on.engines[0], -2, 0.72), intake),
        Marking(on_loft(on.body, 8, 4.4, -14, -0.4), rescue),
        Marking(
            on_wing(on.near_wing, 0.17, 0.79, 0.05, -0.12), text(0, 0, 1.5, "NO STEP")
        ),
        Marking(on_loft(on.booster, 8, -2.88), booster),
        Marking(on_loft(on.body, -4, 5.05, -17, -0.4), number_art(3.6, "start")),
        Marking(on_fin(on.fin, 0.50, 0.46), number_art(3.8), True),
        Marking(
            on_fin(on.fin, 0.31, 0.47), text(0, 0, 1.7, "KR", "tk", "middle"), True
        ),
        Marking(on_wing(on.far_wing, 0.5, 0.62, -0.05, -0.2), number_art(7.5), True),
    ]
    # On the far side, letters run from the tail to the nose.
    far = [
        Marking(on_loft(on.body, 184, 4.6, 17, 0.4), number_art(3.6, "start")),
        Marking(on_loft(on.engines[1], 182, -0.4, 14, 0.3), intake),
        Marking(on_fin(on.far_fin, 0.50, 0.46, -1), number_art(3.8), True),
        Marking(
            on_fin(on.far_fin, 0.31, 0.47, -1),
            text(0, 0, 1.7, "KR", "tk", "middle"),
            True,
        ),
    ]
    return drawn, far


# --- Views --------------------------------------------------------------------


@dataclass(slots=True, frozen=True)
class Drawing:
    view: str
    outline: str  # the painted areas, grouped so that the page can pick one
    overlays: dict[str, str]  # CSS class to path data, in drawing order
    markings: str
    bounds: tuple[float, float, float, float]
    wear: list[Json]  # the wear, as outlines on the model's own surface

    def svg(self, *, without: tuple[str, ...] = ()) -> str:
        shape = f"jf-{self.view}"
        body = f'<g id="{shape}">{self.outline}</g>'
        for css, data in self.overlays.items():
            if css == "lu":
                body += f'<use href="#{shape}" class="lo"/>'
            if css not in without:
                body += f'<path class="{css}" d="{data}"/>'
        return body


def draw(view: str) -> Drawing:
    craft, anchors = build_aircraft()
    camera = VIEWS[view].fit([part.grid for part in craft.parts])
    raster = rasterise(craft, camera)
    near = maximum_filter(raster.depth, 3)

    areas: dict[str, dict[str, str]] = {}
    for index, name in enumerate(raster.names):
        mask = raster.owner == index
        data = trace(mask, min_area=5) if mask.sum() >= MIN_PART_PIXELS else ""
        if data:
            part = raster.parts[name]
            fills = areas.setdefault(AREAS.get(part.kind, "body"), {})
            fills[part.fill] = fills.get(part.fill, "") + data
    outline = "".join(
        f'<g data-part="{area}">'
        + "".join(f'<path class="{c}" d="{d}"/>' for c, d in fills.items())
        + "</g>"
        for area, fills in areas.items()
    )

    trim = np.zeros(raster.owner.shape, bool)
    for index, name in enumerate(raster.names):
        paint = raster.parts[name].trim
        if paint:
            trim |= (raster.owner == index) & paint.covers(raster.position)
    # The fins lean opposite ways, so shading would make one white and one grey.
    skin = raster.showing(lambda part: part.fill == "ja" and part.kind != "fin")
    glass = raster.showing(lambda part: part.fill == "jg")
    lines = trace_lines(craft, camera, near)

    overlays = {
        "js": trace(skin & (raster.light < 0.33), 0.4, 26, 1.6),
        "jgs": trace(glass & (raster.light < 0.62), 0.4, 26, 1.6),
        "jr": trace(trim),
    }
    # The three-view sheets are technical drawings, so they have no wear or rivets.
    if not camera.ortho:
        overlays["jch"] = trace_wear(raster)
    overlays["lp"] = lines["lp"]
    if not camera.ortho:
        overlays["lv"] = lines["lv"]
    overlays["lm"] = lines["lm"]
    overlays["la"] = lines["la"]
    overlays["lu"] = trace(raster.owner >= 0, min_area=20)

    drawn, _ = markings(anchors)
    laid = "".join(lay_marking(camera, near, mark) for mark in drawn)
    ys, xs = np.nonzero(raster.owner >= 0)
    x0, y0, x1, y1 = (
        float(v) / OVERSAMPLE for v in (xs.min(), ys.min(), xs.max(), ys.max())
    )
    wear = [] if camera.ortho else lift(overlays["jch"], raster)
    return Drawing(view, outline, overlays, laid, (x0, y0, x1, y1), wear)


# --- 3D model for the browser --------------------------------------------------


def rounded(values: ArrayLike, places: int = 3) -> list[Json]:
    """Plain numbers, without trailing zeros, to keep the page small."""
    flat = np.round(np.asarray(values, float), places).ravel() + 0.0
    return [int(v) if v == int(v) else float(v) for v in flat]


def coarse(grid: Floats) -> dict[str, Json]:
    """A grid that no shape describes. Discs need only a centre and a rim."""
    if len(grid) == 8:
        grid = grid[[0, -1]]
    grid = grid[:, :: max(1, (grid.shape[1] - 1) // 32)]
    return {"columns": grid.shape[1], "points": rounded(grid)}


def export_model(view: str, wear: list[Json]) -> str:
    """Everything the page needs to rebuild the aircraft and match its first pose."""
    craft, anchors = build_aircraft()
    camera = VIEWS[view].fit([part.grid for part in craft.parts])
    shapes: list[Loft | Surface] = []

    def index(shape: Loft | Surface) -> int:
        for i, known in enumerate(shapes):
            if known is shape:
                return i
        shapes.append(shape)
        return len(shapes) - 1

    names = list(dict.fromkeys(part.name for part in craft.parts))
    parts: list[Json] = []
    for part in craft.parts:
        entry: dict[str, Json] = {
            "id": names.index(part.name) + 1,
            "area": AREAS.get(part.kind, "body"),
            "fill": part.fill,
        }
        if part.trim:
            entry["trim"] = rounded([part.trim.axis, part.trim.low, part.trim.high])
        if part.shape:
            entry["shape"] = index(part.shape)
            if part.cap is not None:
                entry["cap"] = part.cap
        else:
            entry["grid"] = coarse(part.grid)
        parts.append(entry)
    lines: list[Json] = []
    for line in craft.lines:
        if line.path:
            shape, start, end, side = line.path
            entry = {"shape": index(shape), "run": rounded([*start, *end, side])}
        else:
            step = max(1, len(line.points) // 16)
            entry = {"points": rounded(line.points[::step])}
        if line.style != "lp":
            entry["style"] = line.style
        lines.append(entry)
    drawn, far = markings(anchors)
    model: dict[str, Json] = {
        "camera": {
            "azimuth": camera.azimuth,
            "elevation": camera.elevation,
            "roll": camera.roll,
            "distance": camera.distance,
            "focal": round(camera.focal, 3),
            "cx": round(camera.cx, 3),
            "cy": round(camera.cy, 3),
        },
        "shapes": [
            {"loft": [rounded(row) for row in shape.stations]}
            if isinstance(shape, Loft)
            else {
                "corners": rounded(shape.corners),
                "thickness": rounded(shape.thickness),
            }
            for shape in shapes
        ],
        "parts": parts,
        "lines": lines,
        "wear": wear,
        "marks": [
            {
                "at": rounded(mark.place[0]),
                "right": rounded(mark.place[1] / np.linalg.norm(mark.place[1])),
                "down": rounded(mark.place[2] / np.linalg.norm(mark.place[2])),
                "art": mark.art,
            }
            for mark in [*drawn, *far]
        ],
    }
    # "</" would end the script element early
    return json.dumps(model, ensure_ascii=False, separators=(",", ":")).replace(
        "</", "<\\/"
    )


# --- Pages --------------------------------------------------------------------


def swap(html: str, pattern: str, art: str, where: str) -> str:
    """Replace the one match of the pattern. Stop if the page has a different structure."""
    result, count = re.subn(pattern, lambda _: art, html, flags=re.DOTALL)
    if count != 1:
        raise SystemExit(
            f"Expected one place for {where}, found {count}. Nothing was written."
        )
    return result


def update_page(html: str, drawings: list[Drawing], model: str) -> str:
    for d in drawings:
        art = f'<g id="jet-{d.view}">{d.svg()}</g><g class="jt" id="marks-{d.view}">{d.markings}</g>'
        marks = rf'<g class="jt" id="marks-{d.view}">(?:<g .*?</g>)*</g>'
        pattern = rf'<g id="jet-{d.view}">.*?{marks}'
        html = swap(html, pattern, art, f"the {d.view} view in {PAGE.name}")
    element = '<script type="application/json" id="model">'
    return swap(
        html, f"{element}.*?</script>", f"{element}{model}</script>", "the 3D model"
    )


def update_gallery(html: str, hero: Drawing) -> str:
    # Rivets and wear are too small to see at plate size.
    art = f'{hero.svg(without=("jch", "lv"))}<g class="jt">{hero.markings}</g></svg>'
    return swap(html, r'<g id="jf-q">.*?</svg>', art, "the aircraft on plate 05")


def main() -> None:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument(
        "--dryrun", action="store_true", help="say what would change, write nothing"
    )
    parser.add_argument(
        "-v", "--verbose", action="store_true", help="print the bounds of each view"
    )
    args = parser.parse_args()

    with ProcessPoolExecutor() as pool:
        drawings = list(pool.map(draw, VIEWS))
    model = export_model("q", drawings[0].wear)
    if args.verbose:
        print(f"model  {len(model):,} characters")
        for d in drawings:
            print(
                f"{d.view:5}  bounds {d.bounds}  {len(d.svg()) + len(d.markings):,} characters"
            )

    # Build both pages before writing either, so a failure leaves them alone.
    updates = {
        PAGE: update_page(PAGE.read_text("utf-8"), drawings, model),
        GALLERY: update_gallery(GALLERY.read_text("utf-8"), drawings[0]),
    }
    for path, html in updates.items():
        name = path.relative_to(ROOT)
        if html == path.read_text("utf-8"):
            print(f"{name}: already up to date")
        elif args.dryrun:
            print(f"{name}: would change")
        else:
            path.write_text(html, "utf-8")
            print(f"{name}: updated")


if __name__ == "__main__":
    main()
