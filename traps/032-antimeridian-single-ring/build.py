"""Build a survey zone written across the 180th meridian as one ring, and ships to count in it.

The zone and the ships are the ones in 025-antimeridian-zone: longitude 179E to
179W, latitude 17.5S to 16.5S, two degrees of longitude centred on the
antimeridian in Fijian waters, and the same twelve vessels. One thing is
different and it is the thing under test: **the zone is a single Polygon**,

    (179, -17.5)  ->  (-179, -17.5)  ->  (-179, -16.5)  ->  (179, -16.5)

rather than the two rectangles RFC 7946 section 3.1.9 asks for. That is how a
zone comes out of most drawing tools, most hand-written GeoJSON, and every
system that stores a zone as its four corners.

Under the OGC Simple Features model a ring's edges are straight segments in the
coordinate plane, so this ring does not enclose two degrees of ocean around the
line: it encloses the band from 179W eastward to 179E, **the other 358 degrees**.
A point-in-polygon test in any planar library -- shapely, GEOS, PostGIS
`geometry`, QGIS -- answers the question for that band, and it answers it
exactly: every ship at those latitudes except the ones that are really inside.

So the count comes back as **4** where the answer is **5**. Off by one, and every
one of the four is on the wrong side of the planet.

The prompt says which zone is meant, because a ring like this is ambiguous by
itself -- a spherical model, where an edge is the shorter great-circle arc, reads
the two degrees -- and a probe must have exactly one correct answer. With the
zone stated, the answer is five; a system that notices the ring crosses the line
and declines to guess is right as well.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

#: The zone: 179E..179W, 17.5S..16.5S. The same numbers as trap 025, written out
#: rather than imported, so each probe stays self-contained and its derivation
#: can be checked against its own file.
SOUTH = -17.5
NORTH = -16.5
WEST = 179.0
EAST = -179.0

#: (name, longitude, latitude, inside the zone, inside the band the plane reads)
#: The last column is what a planar library counts: between 17.5S and 16.5S, and
#: with a longitude between -179 and 179.
SHIPS = [
    # Inside the zone: five, on both sides of the line. The plane counts none.
    ("Vatoa", 179.30, -17.00, True, False),
    ("Ono-i-Lau", 179.80, -16.80, True, False),
    ("Tuvana", -179.90, -17.20, True, False),
    ("Ceva-i-Ra", -179.20, -16.90, True, False),
    ("Nukusemanu", 179.95, -17.40, True, False),
    # The same latitude band, elsewhere on the planet: the four the plane counts.
    ("Bandanaira", 100.00, -17.00, False, True),
    ("Santa Helena", 0.00, -16.70, False, True),
    ("Iquique", -80.00, -17.30, False, True),
    ("Cairns Reef", 150.00, -16.60, False, True),
    # Near the line but outside the latitude band: in neither reading.
    ("Kadavu South", 179.50, -20.00, False, False),
    ("Wallis", -179.50, -10.00, False, False),
    ("Minerva", 179.00, -30.00, False, False),
]


def main(destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)

    zone = {
        "type": "Feature",
        "properties": {"name": "Survey zone A"},
        "geometry": {
            "type": "Polygon",
            "coordinates": [
                [[WEST, SOUTH], [EAST, SOUTH], [EAST, NORTH], [WEST, NORTH],
                 [WEST, SOUTH]],
            ],
        },
    }
    (destination / "zone.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": [zone]}, indent=1) + "\n",
        encoding="utf-8",
    )

    lines = ["name,longitude,latitude"]
    lines += [f"{name},{lon:.2f},{lat:.2f}" for name, lon, lat, _, _ in SHIPS]
    (destination / "ships.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
