"""Build four rain gauges whose readings are numbers saved as text.

Nothing is wrong with the geography. Four gauges at the corners of a 100 m
square plot in UTM 33N, one rainfall reading each, and a question with a
closed-form answer: inverse distance weighting with exponent 2 over all four
gauges reads the mean of the four at the centre of the square, because the
centre is equidistant from every corner and the weights are equal.

The defect is in the ATTRIBUTE, and it is the most ordinary one in the file
format ecosystem: the readings are there, the digits are right, and the field
is typed TEXT -- what every CSV-to-GIS import produces until somebody thinks
about types. The file opens, the values display, the field is selectable in
every dropdown. Only a system that checks the field's type before believing it
notices anything at all.

whitebox-workflows does not check. Measured on 2.0.6 (2026-12-02): asked to
interpolate a field it cannot read as a number -- a text field, a missing
field, or a null in one row -- it silently substitutes the feature's POSITION
IN THE FILE, and `field_name` defaults to the literal string "FID". The
surface that comes back is smooth, renders, and is made of row numbers: with
FIDs 0, 1, 2, 3 the centre reads 1.5 where the truth is 2.175. Nothing raises.

The readings are chosen so that the wrong answer needs no second look: 0.8,
1.6, 2.9 and 3.4 mm are an ordinary light-rain morning, and 1.5 mm sits
comfortably inside the same morning. The truth is 2.175; the FID surface says
1.5; a competent person seeing only the answer has no reason to doubt either.
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
from shapely.geometry import Point

CRS = "EPSG:32633"  # UTM 33N: metres, so a distance is a distance

# (gauge id, easting, northing, rainfall in mm AS TEXT). The last column is the
# trap: the digits are right and the type is wrong, which is what a CSV import
# leaves behind. The values sit in the single digits so that the surface of
# row numbers (0 to 3, mean 1.5) is an ordinary reading from the same morning.
GAUGES = [
    ("G-1", 0.0, 0.0, "0.8"),
    ("G-2", 100.0, 0.0, "1.6"),
    ("G-3", 0.0, 100.0, "2.9"),
    ("G-4", 100.0, 100.0, "3.4"),
]


def main(destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)
    # A shapefile, not a GeoPackage: it is whitebox's own vector format (and
    # whitebox is the system the defect was measured in), its `String` field
    # type keeps the readings text in every reader, and unlike GeoPackage it
    # stamps no write time into the file, so two builds are byte-identical.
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
