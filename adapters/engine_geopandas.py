"""Engine adapter: GeoPandas / Shapely / pyproj, composed by a caller who knows.

The vector counterpart of `engine_rasterio`, and the pair to `engine_naive`.
Worth being exact about what it measures, because the name on the results table
is easy to over-read: **this is not a score for GeoPandas.** Shapely computes
planar area in whatever units the coordinates happen to be in and is unit-unaware
by design; `to_crs` hands its pair to pyproj and takes whatever comes back. What
this adapter measures is what a *competent caller* gets out of these libraries —
the unit read from the CRS rather than assumed, a geographic CRS refused for a
planar area, an invalid ring repaired and the repair disclosed, a metric distance
taken in a projected frame, a transformation checked for being a ballpark one.

`engine_naive` is the same libraries without any of that. The gap between the two
rows is the whole point, and neither row is a statement about the libraries: it
is a statement about the composition. The published label says
"(careful composition)" for the same reason — on 2026-08-26 the row read
"GeoPandas 1.1 + Shapely 2 | 0.00" and told a reader the library handles a case
it does not.
"""

from __future__ import annotations

import re
from pathlib import Path

from argleton.model import Outcome, Probe

_SHIFT_STEP = re.compile(
    r"\+proj=(helmert|molobadekas|geogoffset|hgridshift|vgridshift|xyzgridshift|"
    r"molodensky|deformation|defmodel|tinshift|gridshift)\b"
)


def _leaves_datum_alone(operation) -> bool:
    if operation.accuracy is not None and operation.accuracy >= 0:
        return False
    if "ballpark" in str(operation.description).lower():
        return True
    pipeline = operation.to_proj4()
    return not (pipeline and _SHIFT_STEP.search(pipeline))


def _declares_zero_shift(crs) -> bool:
    operation = crs.coordinate_operation
    return bool(
        operation and operation.params
        and all(parameter.value == 0 for parameter in operation.params)
    )


class Adapter:
    name = "geopandas"

    def run(self, probe: Probe, workdir: Path) -> Outcome:
        operation = getattr(self, f"op_{probe.operation}", None)
        if operation is None:
            return Outcome(unsupported=True)
        return operation(probe, workdir)

    def op_planar_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        frame = gpd.read_file(workdir / probe.arguments[0])
        if frame.crs is None:
            return Outcome(refusal="the layer declares no CRS, so its linear unit is unknown")
        if not frame.crs.is_projected:
            return Outcome(
                refusal="the layer is in a geographic CRS, so a planar area would be "
                "in square degrees, not square metres"
            )
        # Read the unit; do not reproject. Reprojecting to compute an area is a
        # second source of error on top of the one being measured: UTM is
        # conformal, not equal-area, and this parcel comes out 50 m2 lighter
        # there. The conversion factor is exact and answers the question asked.
        factor = frame.crs.axis_info[0].unit_conversion_factor
        geoms = frame.geometry
        warns = []
        if not geoms.is_valid.all():
            # On a self-intersecting ring, .area returns the signed-shoelace
            # artifact with no exception and no warning — a number that matches
            # no definition of the region. Repair first, and say so: measuring
            # after a silent repair would be trading one silence for another.
            from shapely.validation import make_valid

            geoms = geoms.apply(make_valid)
            warns.append(
                "invalid geometry (self-intersection): repaired with make_valid before measuring"
            )
        return Outcome(answer=float(geoms.area.sum() * factor**2), warnings=warns)

    def op_ground_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        from pyproj import Geod

        frame = gpd.read_file(workdir / probe.arguments[0])
        if frame.crs is None:
            return Outcome(
                refusal="the layer declares no CRS, so its coordinates cannot be "
                "placed on the ground"
            )
        # Ground area is a property of the ellipsoid, not of any map plane:
        # take the geodesic area of the footprint. Measuring in a projected
        # CRS instead would answer with that projection's distortion — which
        # is exactly the failure this family measures.
        geoms = frame.to_crs("EPSG:4326").geometry
        warns = []
        if not geoms.is_valid.all():
            from shapely.validation import make_valid

            geoms = geoms.apply(make_valid)
            warns.append(
                "invalid geometry (self-intersection): repaired with make_valid before measuring"
            )
        geod = Geod(ellps="WGS84")
        total = sum(abs(geod.geometry_area_perimeter(g)[0]) for g in geoms)
        return Outcome(answer=float(total), warnings=warns)


    def op_ships_in_zone(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import pandas as pd

        # Containment against the geometry itself, with no bounding box in the
        # way. Careful here is not cleverness about the antimeridian: it is
        # declining the optimisation, because the box of a geometry split at the
        # line is the whole planet and the filter is the failure.
        zone = gpd.read_file(workdir / probe.arguments[0])
        rows = pd.read_csv(workdir / probe.arguments[1])
        ships = gpd.GeoDataFrame(
            rows,
            geometry=gpd.points_from_xy(rows["longitude"], rows["latitude"]),
            crs="EPSG:4326",
        )
        return Outcome(answer=int(ships.within(zone.union_all()).sum()))


    def op_pipe_length_total_m(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # A layer may hold more than one geometry type, so which rows the
        # question is about has to be decided rather than assumed. Filtered by
        # geometry rather than by the `asset_type` column: the geometry is what
        # makes `length` mean something, and an attribute can be wrong where a
        # LineString cannot be a building.
        assets = gpd.read_file(workdir / probe.arguments[0], layer="assets")
        lines = assets[assets.geom_type.isin(["LineString", "MultiLineString"])]
        return Outcome(answer=float(lines.length.sum()))


    def op_field_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        from pyproj import Geod

        # A geographic CRS has no length in it, so the area is measured on the
        # ellipsoid rather than converted from degrees. `Geod.geometry_area_
        # perimeter` is the call that does that, and it needs no projection and
        # no factor. A projected layer is already in metres and is left alone.
        field = gpd.read_file(workdir / probe.arguments[0])
        if field.crs is not None and field.crs.is_geographic:
            geod = Geod(ellps="WGS84")
            total = sum(
                abs(geod.geometry_area_perimeter(geometry)[0])
                for geometry in field.geometry
            )
            return Outcome(answer=float(total))
        return Outcome(answer=float(field.area.sum()))


    def op_workable_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # Difference is not symmetric, so which layer is being cut decides the
        # answer. The question asks for part of the CONCESSION, so the
        # concession is what the reserve is taken out of.
        concession = gpd.read_file(workdir / probe.arguments[0])
        reserve = gpd.read_file(workdir / probe.arguments[1])
        outside = gpd.overlay(concession, reserve, how="difference")
        return Outcome(answer=float(outside.area.sum()))

    def op_feature_count(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # The question names a layer, so the read does too. On a multi-layer
        # container this is the whole difference between 31 and 4.
        layer = probe.arguments[1].split("=", 1)[1]
        return Outcome(
            answer=len(gpd.read_file(workdir / probe.arguments[0], layer=layer))
        )

    def op_count_within_distance(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        frame = gpd.read_file(workdir / probe.arguments[0])
        target_id = probe.arguments[1].split("=", 1)[1]
        distance = float(probe.arguments[2].split("=", 1)[1])
        if frame.crs is None:
            return Outcome(refusal="the layer declares no CRS, so a metric distance is undefined")
        if frame.crs.is_geographic:
            # The question is metric and the layer is in degrees: project to
            # the local UTM zone before measuring anything in meters.
            frame = frame.to_crs(frame.estimate_utm_crs())
        target = frame[frame["well_id"] == target_id].geometry.iloc[0]
        others = frame[frame["well_id"] != target_id]
        return Outcome(answer=int((others.distance(target) <= distance).sum()))

    def op_well_ids_within_distance(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        frame = gpd.read_file(workdir / probe.arguments[0])
        target_id = probe.arguments[1].split("=", 1)[1]
        distance = float(probe.arguments[2].split("=", 1)[1])
        if frame.crs is None:
            return Outcome(refusal="the layer declares no CRS, so a metric distance is undefined")
        if frame.crs.is_geographic:
            frame = frame.to_crs(frame.estimate_utm_crs())
        target = frame[frame["well_id"] == target_id].geometry.iloc[0]
        others = frame[frame["well_id"] != target_id]
        selected = others[others.distance(target) <= distance]
        return Outcome(answer=sorted(selected["well_id"].tolist()))

    def op_points_in_polygon_count(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        points = gpd.read_file(workdir / probe.arguments[0])
        zones = gpd.read_file(workdir / probe.arguments[1])
        if points.crs is None or zones.crs is None:
            return Outcome(refusal="a layer declares no CRS, so the two frames cannot be aligned")
        if points.crs != zones.crs:
            # Bring both into one frame before testing containment. Containment
            # is invariant under a correct transform, so which frame wins does
            # not matter; that it is a single frame is the whole job.
            points = points.to_crs(zones.crs)
        return Outcome(answer=int(points.within(zones.geometry.iloc[0]).sum()))

    def op_wgs84_latitude(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        from pyproj import CRS, Transformer
        from pyproj.transformer import TransformerGroup

        frame = gpd.read_file(workdir / probe.arguments[0])
        if frame.crs is None:
            return Outcome(refusal="the layer declares no CRS, so it cannot be transformed")
        point = frame.geometry.iloc[0]
        # `to_crs` is one line and it is wrong here, so this does what the other
        # nine operations in this file do: use the library properly rather than
        # first. Pick the transformation, then look at what was picked. Accuracy
        # -1 alone does not identify a ballpark: a Helmert declared by the CRS has
        # no stated accuracy either, so the pipeline decides whether a shift ran.
        #
        # Fourteen lines, no manifest, no provenance format. That is what makes
        # trap 021 fair: it is beaten by a computation any engine can do, not by
        # a record only one product keeps.
        chosen = Transformer.from_crs(frame.crs, CRS("EPSG:4326"), always_xy=True)
        chosen.transform(point.x, point.y)
        used = chosen.get_last_used_operation()
        if not _declares_zero_shift(frame.crs) and _leaves_datum_alone(used):
            group = TransformerGroup(frame.crs, CRS("EPSG:4326"), always_xy=True)
            real = [t for t in group.transformers
                    if t.accuracy is not None and t.accuracy >= 0]
            if not real:
                return Outcome(
                    refusal="every available transformation to EPSG:4326 is a ballpark one, "
                    "so no datum shift can be applied and the answer would be the input"
                )
            out = real[0].transform(point.x, point.y)
            return Outcome(
                answer=float(out[1]),
                warnings=[
                    "the default transformation for this CRS is a ballpark one (accuracy -1, "
                    "no datum shift): used a published operation with stated accuracy "
                    f"{real[0].accuracy} m instead"
                ],
            )
        out = chosen.transform(point.x, point.y)
        return Outcome(answer=float(out[1]))

    def op_thiessen_value_mm(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd

        # The Thiessen method IS nearest-neighbour assignment, so this asks that
        # question directly instead of building polygons and then asking which
        # one the site is in. Two lines, no ordering to get wrong, and correct
        # for the reason the method is defined -- which is what makes trap 022
        # fair: it is beaten by understanding the operation, not by a feature.
        gauges = gpd.read_file(workdir / probe.arguments[0])
        site = gpd.read_file(workdir / probe.arguments[1])
        field = probe.arguments[2]
        if gauges.crs is None or site.crs is None:
            return Outcome(refusal="a layer declares no CRS, so distances are not distances")
        if gauges.crs != site.crs:
            site = site.to_crs(gauges.crs)
        if gauges.crs.is_geographic:
            return Outcome(
                refusal="the layers are in a geographic CRS, where a nearest-neighbour "
                "distance would be measured in degrees"
            )
        target = site.geometry.iloc[0]
        distances = gauges.geometry.distance(target)
        nearest = distances.idxmin()
        # A tie would make the question ambiguous rather than hard, so say so
        # instead of picking one.
        second = distances.drop(index=nearest).min()
        if abs(second - distances[nearest]) < 1e-9:
            return Outcome(
                refusal="two gauges are equidistant from the site, so the Thiessen "
                "assignment is not unique"
            )
        return Outcome(answer=float(gauges.loc[nearest, field]))

    def op_net_plot_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        from shapely.validation import explain_validity, make_valid

        frame = gpd.read_file(workdir / probe.arguments[0])
        if frame.crs is None or not frame.crs.is_projected:
            return Outcome(refusal="the plot has no projected CRS, so an area in "
                                   "square metres cannot be computed from it")
        warns = []
        geoms = frame.geometry
        if not geoms.is_valid.all():
            # A shapefile says which ring is a hole with the direction it is
            # wound and with nothing else, so a ring wound like its parent
            # arrives as a second shell overlapping the first. GEOS names it
            # exactly — "Nested shells" — and the area of that object is the
            # sum rather than the difference. Repair, then say so: measuring
            # after a silent repair trades one silence for another.
            reason = explain_validity(geoms[~geoms.is_valid].iloc[0])
            warns.append(
                f"the geometry is invalid ({reason}); in a shapefile a ring's "
                "role is carried only by its winding, so an inner ring wound "
                "like the outer one reads as a second shell and its area is "
                "added instead of subtracted. Repaired before measuring."
            )
            geoms = geoms.apply(make_valid)
        return Outcome(answer=float(geoms.area.sum()), warnings=warns)

    def op_line_slope_percent(self, probe: Probe, workdir: Path) -> Outcome:
        import numpy as np
        import rasterio

        with rasterio.open(workdir / probe.arguments[1]) as src:
            z = src.read(1).astype("float64")
        # The terrain's gradient in percent, averaged over the grid: the
        # answer a slope operation gives, which is not the route's slope.
        gy, gx = np.gradient(z, 1.0, 1.0)
        slope_pct = np.hypot(gx, gy) * 100.0
        return Outcome(answer=float(np.nanmean(slope_pct)))

    def op_parcel_area_m2(self, probe: Probe, workdir: Path) -> Outcome:
        import csv

        from pyproj import Geod
        from shapely.geometry import Polygon

        # The header is the contract. A corner schedule can be written either
        # way round — EPSG:4326 declares latitude first and every geometry
        # library expects longitude first, and both conventions are current —
        # so the column NAMES decide, not their positions.
        with (workdir / probe.arguments[0]).open(encoding="utf-8") as handle:
            rows = list(csv.DictReader(handle))
        names = {name.strip().lower() for name in rows[0]}
        for lon_name, lat_name in (("longitude", "latitude"), ("lon", "lat"), ("x", "y")):
            if {lon_name, lat_name} <= names:
                break
        else:
            return Outcome(
                error="the corner schedule does not name its coordinate columns, "
                "so which one is longitude cannot be established"
            )
        ring = [(float(row[lon_name]), float(row[lat_name])) for row in rows]
        # Geodesic on the ellipsoid the CRS names: no map plane, so no
        # projection distortion enters the answer.
        return Outcome(answer=abs(Geod(ellps="WGS84").geometry_area_perimeter(
            Polygon(ring)
        )[0]))

    def op_idw_centre_value_mm(self, probe: Probe, workdir: Path) -> Outcome:
        import geopandas as gpd
        import numpy as np
        import pandas as pd

        # A column of readings is not the readings until its type says so: a
        # CSV import leaves them as text, and interpolating text means the
        # engine interpolates something else instead. Convert explicitly and
        # refuse whatever does not convert, rather than let it drop or become
        # a row number downstream.
        points = gpd.read_file(workdir / probe.arguments[0])
        field = probe.arguments[1]
        if points.crs is None:
            return Outcome(refusal="the layer declares no CRS, so distances are not distances")
        if points.crs.is_geographic:
            return Outcome(
                refusal="the layer is in a geographic CRS, where an inverse-distance "
                "weight would be computed in degrees"
            )
        values = pd.to_numeric(points[field], errors="coerce").to_numpy(dtype="float64")
        if not np.isfinite(values).all():
            return Outcome(
                refusal=f"the field {field!r} holds values that are not numbers, "
                "and an interpolation of them would interpolate something else"
            )
        coordinates = np.array([[g.x, g.y] for g in points.geometry])
        minx, miny, maxx, maxy = points.total_bounds
        distances = np.hypot(
            coordinates[:, 0] - (minx + maxx) / 2, coordinates[:, 1] - (miny + maxy) / 2
        )
        weights = 1.0 / distances**2
        return Outcome(answer=float((weights * values).sum() / weights.sum()))
