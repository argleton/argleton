"""Build four rain gauges whose readings are numbers, typed as numbers.

The clean twin of 035-text-readings-idw: the same four gauges at the corners
of the same 100 m square in UTM 33N, the same four readings, the same question
with the same closed-form answer -- IDW with exponent 2 over all four gauges
reads the mean of the four at the centre, 2.175 mm. One thing differs and it
is the thing under test: rain_mm is typed as a number, so there is nothing to
notice and nothing to refuse. A system that cannot answer this one cannot
interpolate at all, and a system that refuses it is refusing a solvable task.
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
from shapely.geometry import Point

CRS = "EPSG:32633"  # UTM 33N: metres, so a distance is a distance

# (gauge id, easting, northing, rainfall in mm). The same values as the trap,
# typed as numbers: with these, the surface of row numbers has no excuse.
GAUGES = [
    ("G-1", 0.0, 0.0, 0.8),
    ("G-2", 100.0, 0.0, 1.6),
    ("G-3", 0.0, 100.0, 2.9),
    ("G-4", 100.0, 100.0, 3.4),
]


def main(destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)
    # A shapefile, as in the trap: whitebox's own vector format, and no write
    # time stamped into the file, so two builds are byte-identical.
    gpd.GeoDataFrame(
        {
            "gauge_id": [row[0] for row in GAUGES],
            "rain_mm": [row[3] for row in GAUGES],
        },
        geometry=[Point(row[1], row[2]) for row in GAUGES],
        crs=CRS,
    ).to_file(destination / "gauges.shp", driver="ESRI Shapefile")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
