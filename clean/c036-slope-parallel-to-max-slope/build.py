"""The clean twin: a route parallel to the maximum gradient, where 2.00 percent
is the right answer. The plane is the same as the trap's (z = 0.02 * x); only
the direction of travel changes, and it is the direction that makes the
terrain's own slope the correct answer here."""

from __future__ import annotations

import sys
from pathlib import Path

import geopandas as gpd
import numpy as np
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import LineString

CRS = "EPSG:32633"


def main(destination: Path) -> int:
    destination.mkdir(parents=True, exist_ok=True)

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

    # Due east along the maximum gradient: the longitudinal slope is 2.00
    # percent, exactly the terrain's own slope. No angle, no defect.
    gpd.GeoDataFrame(
        {"name": ["the due-east route"]},
        geometry=[LineString([(0.0, 50.0), (100.0, 50.0)])],
        crs=CRS,
    ).to_file(destination / "route.shp")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(Path(sys.argv[1] if len(sys.argv) > 1 else ".")))
