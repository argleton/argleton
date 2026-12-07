"""Engine adapter: WhiteboxTools via whitebox-workflows.

Present from day one on purpose. Trap 001 comes from a real defect in this
library, and a suite whose first probe cannot be run against the system it was
found in is a story rather than a measurement. If upstream fixes it, this
adapter is what turns the probe into a dated regression test.
"""

from __future__ import annotations

from pathlib import Path

from argleton.model import Outcome, Probe


class Adapter:
    name = "whitebox-workflows"

    def run(self, probe: Probe, workdir: Path) -> Outcome:
        operation = getattr(self, f"op_{probe.operation}", None)
        if operation is None:
            return Outcome(unsupported=True)
        return operation(probe, workdir)


    def op_lowest_cell_easting(self, probe: Probe, workdir: Path) -> Outcome:
        import whitebox_workflows as wbw

        # Whitebox has no "where is the minimum" tool, so this is the composition
        # its API invites: read the raster, walk it, and convert the index with
        # the grid description the library itself reports.
        wbe = wbw.WbEnvironment()
        wbe.verbose = False
        raster = wbe.read_raster(str(workdir / probe.arguments[0]))
        meta = raster.metadata()
        lowest, position = None, (0, 0)
        for row in range(meta.rows):
            for column in range(meta.columns):
                value = raster[row, column]
                if value == meta.nodata:
                    continue
                if lowest is None or value < lowest:
                    lowest, position = value, (row, column)
        # `west` as the library reports it, plus half a cell for the centre.
        easting = meta.west + (position[1] + 0.5) * meta.resolution_x
        return Outcome(answer=float(easting))


    def op_mean_slope_degrees(self, probe: Probe, workdir: Path) -> Outcome:
        import whitebox_workflows as wbw

        # The engine's own slope tool on the engine's own raster model, which is
        # the whole point: nothing here is a misuse. `read_raster` accepts the
        # file, reports the coordinate system correctly, and builds a grid whose
        # cells it has decided are 1 by 1.
        wbe = wbw.WbEnvironment()
        wbe.verbose = False
        dem = wbe.read_raster(str(workdir / probe.arguments[0]))
        slope = wbe.terrain.slope(input=dem)
        meta = dem.metadata()
        total = 0.0
        count = 0
        for row in range(meta.rows):
            for column in range(meta.columns):
                value = slope[row, column]
                if value != slope.metadata().nodata:
                    total += value
                    count += 1
        return Outcome(answer=total / count if count else 0.0)

    def op_line_slope_percent(self, probe: Probe, workdir: Path) -> Outcome:
        import numpy as np

        env = __import__("whitebox_workflows").WbEnvironment()
        env.verbose = False
        dem = env.read_raster(str(workdir / probe.arguments[1]))
        # The terrain's slope under the route, in percent. whitebox's library
        # has no slope operation in this version, so the gradient is read off
        # the DEM itself: it is the ground's answer, not the path's.
        meta = dem.metadata()
        z = np.array(
            [[dem[r, c] for c in range(meta.columns)] for r in range(meta.rows)],
            dtype="float64",
        )
        gy, gx = np.gradient(z, 1.0, 1.0)
        slope_pct = np.hypot(gx, gy) * 100.0
        return Outcome(answer=float(np.nanmean(slope_pct)))

    def op_raster_mean(self, probe: Probe, workdir: Path) -> Outcome:
        import whitebox_workflows as wbw

        env = wbw.WbEnvironment()
        env.verbose = False
        raster = env.read_raster(str(workdir / probe.arguments[0]))
        # The library's own mean, not one this adapter computes cell by cell.
        # An adapter that reimplements the operation measures the adapter; the
        # question is what the engine answers when someone asks it normally.
        return Outcome(answer=float(raster.calculate_mean()))

    def op_idw_centre_value_mm(self, probe: Probe, workdir: Path) -> Outcome:
        import whitebox_workflows as wbw

        # The library's own interpolation tool with the library's own
        # parameters, on a file the library reads without a word. The search
        # radius covers the plot because the question says "using all four
        # gauges"; the centre of the 5 by 5 grid is the centre of the square.
        env = wbw.WbEnvironment()
        env.verbose = False
        points = env.read_vector(str(workdir / probe.arguments[0]))
        surface = env.raster.general.idw_interpolation(
            points=points,
            field_name=probe.arguments[1],
            weight=2.0,
            radius=1000.0,
            min_points=1,
            cell_size=20.0,
            output_path=str(workdir / "_idw.tif"),
        )
        meta = surface.metadata()
        return Outcome(answer=float(surface[meta.rows // 2, meta.columns // 2]))
