"""Build a 2 percent plane and a route that crosses it at 45 degrees.

The plane is z = 0.02 * x: rise per metre east. The route from (0, 0) to
(100, 100) runs at 45 degrees to east, so its longitudinal slope is
0.02 * cos(45) = 1.41 percent. The terrain's own slope under that same line is
0.02 = 2.00 percent. Both numbers are ordinary slopes; the question is which
one a system reports when asked for the route's.
"""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import LineString

CRS = "EPSG:32633"  # UTM 33N: metres, so the slope is dimensionless


def main(destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)

    # A 101 by 101 cell grid, one metre per cell, covering 0..100 m. The height
    # at cell (row, col) is 0.02 * col, so the gradient magnitude is 0.02
    # everywhere and the route's diagonal is the only direction that matters.
    x = np.arange(101, dtype="float64") * 1.0
    z = np.repeat((0.02 * x)[np.newaxis, :], 101, axis=0)
    with rasterio.open(
        destination / "dem.tif",
        "w",
        driver="GTiff",
        width=101,
        height=101,
        count=1,
        dtype="float64",
        crs=CRS,
        transform=from_origin(0.0, 100.0, 1.0, 1.0),
        nodata=-9999.0,
    ) as dst:
        dst.write(z, 1)

    # The route: one straight diagonal from (0, 0) to (100, 100) in UTM 33N.
    gpd.GeoDataFrame(
        {"name": ["the 45-degree route"]},
        geometry=[LineString([(0.0, 0.0), (100.0, 100.0)])],
        crs=CRS,
    ).to_file(destination / "route.shp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
