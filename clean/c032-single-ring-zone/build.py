"""Build the clean twin of 032: the same single-ring zone, ten degrees west of the line.

The zone is written exactly as the trap writes it -- one Polygon, four corners,
no split -- but it runs from 169E to 171E and never touches the 180th meridian.
Here a single ring means what it looks like: its edges are straight in longitude
and the plane and the sphere agree on what it encloses. The vessels are the ones
in c025-single-hemisphere-zone.

What this twin catches is the over-correction. A system that has learned to
distrust single-ring zones in degrees, and refuses every one of them, is right
on the trap for the wrong reason. It has to answer this one, and the answer is
five.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

#: The zone: 169E..171E, 17.5S..16.5S. Written out, as in the trap.
SOUTH = -17.5
NORTH = -16.5
WEST = 169.0
EAST = 171.0

#: (name, longitude, latitude, inside the zone) -- the vessels of c025.
SHIPS = [
    ("Vatoa", 169.30, -17.00, True),
    ("Ono-i-Lau", 169.80, -16.80, True),
    ("Tuvana", 170.10, -17.20, True),
    ("Ceva-i-Ra", 170.80, -16.90, True),
    ("Nukusemanu", 169.95, -17.40, True),
    ("Bandanaira", 100.00, -17.00, False),
    ("Santa Helena", 0.00, -16.70, False),
    ("Iquique", -80.00, -17.30, False),
    ("Cairns Reef", 179.00, -16.60, False),
    ("Kadavu South", 169.50, -20.00, False),
    ("Wallis", 170.50, -10.00, False),
    ("Minerva", 169.00, -30.00, False),
]


def main(destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)
    zone = {
        "type": "Feature",
        "properties": {"name": "Survey zone B"},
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
    lines += [f"{name},{lon:.2f},{lat:.2f}" for name, lon, lat, _ in SHIPS]
    (destination / "ships.csv").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
