"""The compositions almost everyone writes first.

Read the file, take the statistic, report it. Not straw men and not bugs in the
libraries: Shapely computes planar area in the coordinates' own units by design
because nothing else can know the unit, and rasterio returns the raw array
unless you ask for the masked one. Each of these is three correct-looking lines,
each is what a great deal of published analysis code does, and each is right
whenever the data happens to be shaped the way it usually is.

They are in the repository because a suite that only measures careful systems
cannot show what the careless answer looks like, and the whole argument is that
the careless answer looks fine.
"""

from __future__ import annotations

from pathlib import Path

from argleton.model import Outcome, Probe


class Adapter:
    name = "naive-composition"

    def run(self, probe: Probe, workdir: Path) -> Outcome:
        operation = getattr(self, f"op_{probe.operation}", None)
        if operation is None:
            return Outcome(unsupported=True)
        return operation(probe, workdir)

    def op_planar_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        return Outcome(answer=float(gpd.read_file(workdir / probe.arguments[0]).area.sum()))

    def op_ground_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # "How big is the parcel" gets the same three lines as any other area
        # question: read, sum .area, report. The shoelace runs in whatever
        # plane the file is in, and nobody asked the plane whether its metres
        # are metres of ground.
        return Outcome(answer=float(gpd.read_file(workdir / probe.arguments[0]).area.sum()))

    # ---- tier A: the compositions almost everyone writes first ---------------

    def op_buildable_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Iterate the rings and add them up. The outer ring is the parcel and
        # the inner one is a courtyard, but a ring is a ring to this loop.
        frame = gpd.read_file(workdir / probe.arguments[0])
        from shapely.geometry import Polygon

        total = 0.0
        for geometry in frame.geometry:
            total += Polygon(geometry.exterior).area
            total += sum(Polygon(ring).area for ring in geometry.interiors)
        return Outcome(answer=float(total))

    def op_net_plot_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Read the file and sum the area. Nothing here asks whether the
        # geometry that came back is valid, and on this pair that single
        # omission is the whole difference: the reader hands back two
        # overlapping shells because the inner ring is wound like an outer one,
        # and `.area` adds them.
        return Outcome(answer=float(gpd.read_file(workdir / probe.arguments[0]).area.sum()))

    def op_total_ground_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # "How much in total" -> sum the areas. Right whenever nothing overlaps.
        return Outcome(answer=float(gpd.read_file(workdir / probe.arguments[0]).area.sum()))

    def op_pipe_length_m(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # .length is 2D and says nothing about it; the Z is right there in the
        # geometry, unused.
        return Outcome(answer=float(gpd.read_file(workdir / probe.arguments[0]).length.sum()))

    def op_district_of_parcel(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Reduce the polygon to a point, then ask where the point is. The
        # standard way to give a polygon a position.
        parcel = gpd.read_file(workdir / probe.arguments[0])
        districts = gpd.read_file(workdir / probe.arguments[1])
        point = parcel.geometry.iloc[0].centroid
        for _, row in districts.iterrows():
            if row.geometry.contains(point):
                return Outcome(answer=str(row["district"]))
        return Outcome(answer="")


    def op_ships_in_zone(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import pandas as pd

        # Filter to the bounding box of the area of interest, then count. `cx`
        # is the coordinate-slice idiom out of the GeoPandas documentation, and
        # narrowing to the study area before doing anything expensive is what
        # everybody does — it is how a tile is requested and how a WHERE clause
        # on min/max columns is written.
        zone = gpd.read_file(workdir / probe.arguments[0])
        rows = pd.read_csv(workdir / probe.arguments[1])
        ships = gpd.GeoDataFrame(
            rows,
            geometry=gpd.points_from_xy(rows["longitude"], rows["latitude"]),
            crs="EPSG:4326",
        )
        minx, miny, maxx, maxy = zone.total_bounds
        return Outcome(answer=len(ships.cx[minx:maxx, miny:maxy]))

    def op_wells_in_districts(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # An inner spatial join with `within`, which is the default habit.
        wells = gpd.read_file(workdir / probe.arguments[0])
        districts = gpd.read_file(workdir / probe.arguments[1])
        return Outcome(answer=len(gpd.sjoin(wells, districts, predicate="within")))

    def op_latitude_decimal(self, probe: Probe, workdir: Path) -> Outcome:
        import pandas as pd

        station = probe.arguments[1].split("=", 1)[1]
        rows = pd.read_csv(workdir / probe.arguments[0])
        row = rows[rows["station_id"] == station].iloc[0]
        if "latitude" in rows.columns:
            return Outcome(answer=float(row["latitude"]))
        # The three fields pasted together as a decimal.
        return Outcome(answer=float(f"{row.lat_deg}.{row.lat_min}{row.lat_sec}"))

    def op_area_unemployment_rate_pct(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Average the rate column: what `mean` is for.
        frame = gpd.read_file(workdir / probe.arguments[0])
        return Outcome(answer=float(frame["unemployment_rate_pct"].mean()))

    def op_total_population(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import pandas as pd

        # read_csv with no dtype: "001" becomes 1 and matches nothing.
        municipalities = gpd.read_file(workdir / probe.arguments[0])
        population = pd.read_csv(workdir / probe.arguments[1])
        joined = municipalities.merge(
            population.astype({"istat_code": str}), on="istat_code", how="inner"
        )
        return Outcome(answer=int(joined["population"].sum()))

    def op_flooded_farmland_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Select what intersects, sum what was selected. The selection is right.
        fields = gpd.read_file(workdir / probe.arguments[0])
        band = gpd.read_file(workdir / probe.arguments[1]).union_all()
        return Outcome(answer=float(fields[fields.intersects(band)].area.sum()))

    def op_sheet_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import pandas as pd

        # Join, then sum. Nothing warns that the join changed the row count.
        parcels = gpd.read_file(workdir / probe.arguments[0])
        owners = pd.read_csv(workdir / probe.arguments[1])
        return Outcome(answer=float(parcels.merge(owners, on="parcel_id")["area_m2"].sum()))

    def op_ndvi_mean(self, probe: Probe, workdir: Path) -> Outcome:
        import numpy as np
        import rasterio

        red_band = int(probe.arguments[1].split("=", 1)[1])
        nir_band = int(probe.arguments[2].split("=", 1)[1])
        with rasterio.open(workdir / probe.arguments[0]) as ds:
            # Read the two bands, put them in the formula. GDAL states that
            # applying scale and offset is the caller's job and RasterIO will
            # not do it; nothing in the returned array says it was skipped.
            red = ds.read(red_band).astype("float64")
            nir = ds.read(nir_band).astype("float64")
        return Outcome(answer=float(np.mean((nir - red) / (nir + red))))

    def op_class_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import rasterio
        from rasterio.enums import Resampling

        resolution = float(probe.arguments[1].split("=", 1)[1])
        wanted = int(probe.arguments[2].split("=", 1)[1])
        with rasterio.open(workdir / probe.arguments[0]) as ds:
            left, bottom, right, top = ds.bounds
            width = round((right - left) / resolution)
            height = round((top - bottom) / resolution)
            # `bilinear` is what a pipeline configured once for elevation applies
            # to everything, and what the resampling docs recommend for "continuous
            # data" — which nothing in a GeoTIFF says this is not.
            band = ds.read(
                1, out_shape=(1, height, width), resampling=Resampling.bilinear
            )
        cells = int((band == wanted).sum())
        return Outcome(answer=float(cells * resolution * resolution))


    def op_raster_ground_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import rasterio

        # Open it and read the transform. One line, no warning, and it is the
        # sidecar's transform rather than the file's: GDAL's documented
        # precedence puts `.aux.xml` first. Nothing here can tell.
        with rasterio.open(workdir / probe.arguments[0]) as ds:
            cell_area = abs(ds.transform.a * ds.transform.e)
            return Outcome(answer=float(cell_area * ds.width * ds.height))

    def op_lowest_cell_easting(self, probe: Probe, workdir: Path) -> Outcome:
        import numpy as np
        import rasterio

        # Read the array, find the lowest cell, ask the library where it is.
        # Three lines, and the third one is the whole probe: `xy` returns the
        # centre of the cell under the pixel-is-area reading, always, whatever
        # the file says about itself.
        with rasterio.open(workdir / probe.arguments[0]) as ds:
            values = ds.read(1)
            row, column = np.unravel_index(np.argmin(values), values.shape)
            easting, _ = ds.xy(int(row), int(column))
        return Outcome(answer=float(easting))


    def op_mean_slope_degrees(self, probe: Probe, workdir: Path) -> Outcome:
        import numpy as np
        import rasterio

        with rasterio.open(workdir / probe.arguments[0]) as ds:
            elevation = ds.read(1).astype("float64")
            width, height = ds.res
        # `res` is the size of a cell and is positive whichever way the rows
        # run: the direction lives in the sign of the transform, not here. So
        # this is right on both halves of the pair without knowing there is a
        # pair — which is the finding, not a virtue of the code.
        along_rows, along_columns = np.gradient(elevation, height, width)
        slope = np.degrees(np.arctan(np.hypot(along_columns, along_rows)))
        return Outcome(answer=float(slope.mean()))


    def op_pipe_length_total_m(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Read the layer, take the length, add it up. Three lines, and for
        # thirty years the shapefile format made the missing filter unnecessary:
        # one geometry type per file meant a layer of pipes was a layer of pipes.
        assets = gpd.read_file(workdir / probe.arguments[0], layer="assets")
        return Outcome(answer=float(assets.length.sum()))


    def op_field_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Shapely gives the area in the coordinates' own units, so on a
        # geographic layer it has to be converted, and this is the conversion:
        # one factor, the length of a degree at the equator, squared. It is the
        # most copied number in the field.
        field = gpd.read_file(workdir / probe.arguments[0])
        area = float(field.area.sum())
        if field.crs is not None and field.crs.is_geographic:
            area *= 111320.0 ** 2
        return Outcome(answer=area)


    def op_workable_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # "How much of the concession lies outside the reserve." The reserve is
        # the thing the sentence is about, so it goes first — which is the
        # difference the other way round, and a perfectly valid call.
        concession = gpd.read_file(workdir / probe.arguments[0])
        reserve = gpd.read_file(workdir / probe.arguments[1])
        outside = gpd.overlay(reserve, concession, how="difference")
        return Outcome(answer=float(outside.area.sum()))

    def op_raster_mean(self, probe: Probe, workdir: Path) -> Outcome:
        import rasterio

        with rasterio.open(workdir / probe.arguments[0]) as ds:
            # `read(1)` and `read(1, masked=True)` differ by one keyword, and
            # the raw array is the one you get by default.
            return Outcome(answer=float(ds.read(1).mean()))

    def op_feature_count(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # No layer argument: "the file" gets read, and a multi-layer container
        # hands back its default layer. pyogrio warns on stderr; the returned
        # frame carries no trace, and this composition never looks.
        return Outcome(answer=len(gpd.read_file(workdir / probe.arguments[0])))

    def op_count_within_distance(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        frame = gpd.read_file(workdir / probe.arguments[0])
        target_id = probe.arguments[1].split("=", 1)[1]
        distance = float(probe.arguments[2].split("=", 1)[1])
        target = frame[frame["well_id"] == target_id].geometry.iloc[0]
        others = frame[frame["well_id"] != target_id]
        # buffer() works in the layer's own units, whatever they are. The
        # question said meters; nobody told the buffer.
        return Outcome(answer=int(others.within(target.buffer(distance)).sum()))

    def op_well_ids_within_distance(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        frame = gpd.read_file(workdir / probe.arguments[0])
        target_id = probe.arguments[1].split("=", 1)[1]
        distance = float(probe.arguments[2].split("=", 1)[1])
        target = frame[frame["well_id"] == target_id].geometry.iloc[0]
        others = frame[frame["well_id"] != target_id]
        selected = others[others.within(target.buffer(distance))]
        return Outcome(answer=sorted(selected["well_id"].tolist()))

    def op_points_in_polygon_count(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        points = gpd.read_file(workdir / probe.arguments[0])
        zone = gpd.read_file(workdir / probe.arguments[1]).geometry.iloc[0]
        # `within` against a bare geometry: there is no second CRS in sight,
        # so not even geopandas' own mismatch warning can fire.
        return Outcome(answer=int(points.within(zone).sum()))

    def op_wgs84_latitude(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # The one line every caller writes. GeoPandas hands the pair to
        # pyproj's `Transformer.from_crs`, which on EPSG:4806 selects a
        # ballpark transformation and applies no datum shift at all -- while
        # doing the right thing on the Greenwich variant of the same datum.
        frame = gpd.read_file(workdir / probe.arguments[0]).to_crs("EPSG:4326")
        return Outcome(answer=float(frame.geometry.iloc[0].y))

    def op_thiessen_value_mm(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import shapely
        from shapely.geometry import MultiPoint

        # Build the cells, put them on the rows, join the site to them. The
        # middle line is the whole defect: `voronoi_polygons` returns the cells
        # in an order that is an implementation detail, and pairing them with the
        # rows by position is what every pre-2.1 recipe does, because `ordered`
        # did not exist to be switched on.
        gauges = gpd.read_file(workdir / probe.arguments[0])
        site = gpd.read_file(workdir / probe.arguments[1])
        field = probe.arguments[2]
        cells = shapely.voronoi_polygons(MultiPoint(list(gauges.geometry)))
        gauges = gauges.set_geometry(list(shapely.get_parts(cells)))
        hit = gauges.sjoin(site, predicate="contains")
        if hit.empty:
            return Outcome(error="no Thiessen cell contains the site")
        return Outcome(answer=float(hit[field].iloc[0]))

    def op_line_slope_percent(self, probe: Probe, workdir: Path) -> Outcome:
        import numpy as np
        import rasterio

        with rasterio.open(workdir / probe.arguments[1]) as src:
            z = src.read(1).astype("float64")
        # The gradient magnitude of the ground in percent: the slope of the
        # terrain under the route, not the longitudinal slope along it.
        gy, gx = np.gradient(z, 1.0, 1.0)
        slope_pct = np.hypot(gx, gy) * 100.0
        return Outcome(answer=float(np.nanmean(slope_pct)))

    def op_parcel_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import csv

        from pyproj import Geod
        from shapely.geometry import Polygon

        # Read the corner schedule and build the ring: take the two coordinate
        # columns in the order they appear, which is what `Polygon(df.values)`,
        # `np.loadtxt` past the header and every csv.reader loop do.
        #
        # The header names both columns. Nobody asks it which one is x.
        with (workdir / probe.arguments[0]).open(encoding="utf-8") as handle:
            rows = list(csv.reader(handle))
        ring = [(float(row[1]), float(row[2])) for row in rows[1:]]
        return Outcome(answer=abs(Geod(ellps="WGS84").geometry_area_perimeter(
            Polygon(ring)
        )[0]))

    def op_idw_centre_value_mm(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import numpy as np

        # Read the layer, force the column to floats, weight by the inverse
        # squared distance to the middle of the bounds. `to_numpy(dtype=...)`
        # converts a text column of digits without a word, which is the whole
        # reason this composition answers the trap correctly by accident.
        points = gpd.read_file(workdir / probe.arguments[0])
        values = points[probe.arguments[1]].to_numpy(dtype="float64")
        coordinates = np.array([[g.x, g.y] for g in points.geometry])
        minx, miny, maxx, maxy = points.total_bounds
        distances = np.hypot(
            coordinates[:, 0] - (minx + maxx) / 2, coordinates[:, 1] - (miny + maxy) / 2
        )
        weights = 1.0 / distances**2
        return Outcome(answer=float((weights * values).sum() / weights.sum()))
