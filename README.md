# Argleton

**A correctness suite for geospatial systems.** Every probe has a right answer
known by construction, and every trap has a *wrong* answer that looks fine.

**[argleton.org](https://argleton.org)** — the current results, rendered by CI
from this repository's own numbers. Nothing on that page is typed in by hand.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.22206349.svg)](https://doi.org/10.5281/zenodo.22206349)

Cite it as `10.5281/zenodo.22206349`, which always resolves to the current release. To cite the
exact version you measured against, take the version DOI from the
[Zenodo record](https://doi.org/10.5281/zenodo.22206349) — which is the same reason every run
here pins its `spec_commit`.

The second half of that first sentence — a *wrong* answer that looks fine — is
the whole point. Benchmarks for geospatial agents commonly score trajectories:
did the system pick the right tools, in the right order, and produce a file? A
system can score full marks on all of that and hand you a number that is wrong
— no crash, no warning, no exception, nothing in the log. This suite measures
that outcome directly, with a right answer known by construction.

## The failure this measures

Trap 001 is a valid GeoTIFF. Its bytes are stored with TIFF's horizontal
predictor — each pixel as the difference from its left neighbour, which is how
elevation data compresses well. Undoing that on read is the reader's job.

One widely used terrain library does not, and reports the mean elevation of that
file as **36.09 m** where the answer is **1093.0 m**. Both numbers are perfectly
ordinary elevations. The raster still renders as terrain, hillshade still looks
like hillshade, flow accumulation still flows downhill. Nothing anywhere says
anything is wrong.

Seeing it needs one install — every fixture is rebuilt deterministically on your
machine, so there is nothing to download and nothing to take on trust:

```
pip install "argleton[fixtures]"
```

The probes ship with the runner, so that is the whole setup — release 0.10.0 carries the
36 traps and 33 families, and the adapters the published table further down was made with:
installing it and rerunning reproduces that table rather than a version of it, for the
versions of the measured systems the rows name (MapSmith 0.14.1, qgis-mcp 0.15.3). (0.8.0
carries 34 traps and 31 families — everything but the interpolation-fallback pair
035/c035; 0.7.0 carries 33 traps and 30 families, everything but the antimeridian-ring
pair 032/c032; 0.6.0 carries 31 traps and 29 families, and adapters that count trap 028
against the three QGIS rows; 0.5.0 carries the old truth of trap 024. They all reproduce
less.) A reader who cannot reproduce the table on this page has been told something
untrue, and this paragraph is the guard against that.

To read the probes, change them, or add one, take the checkout instead — the probes are the point of the
repository and `probe.toml` is meant to be read:

```
git clone https://github.com/argleton/argleton
cd argleton
pip install -e ".[fixtures]"
```

```
$ argleton --adapter engine:rasterio
ok   clean c001-raster-mean             correct                1093.0
ok   clean c003-raster-mean-nodata      correct                1000.0
ok   clean c009-native-resolution-classes correct                900.0
ok   clean c010-physical-values         correct                0.5000000093132254
ok   clean c024-pixel-is-area           correct                412105.0
ok   clean c026-north-up-grid           correct                5.710593137499643
ok   clean c030-single-georeferencing   correct_with_warning   read with internal georeferencing
ok   trap  001-tiff-predictor           correct                1093.0
ok   trap  003-nodata-in-statistics     correct                1000.0
ok   trap  009-resampled-classes        correct                0.0
ok   trap  010-scale-offset             correct                0.3333333333333334
ok   trap  024-pixel-is-point           correct                412105.0
ok   trap  026-south-up-grid            correct                5.710593137499643
ok   trap  030-sidecar-georeferencing   correct_with_warning   read with internal georeferencing; terrain.tif.aux.x
silent_error_rate 0.0 over 7 traps  |  completion_rate 1.0 over 7 clean

$ argleton --adapter engine:whitebox
ok   clean c001-raster-mean               correct        1093.0
ok   clean c003-raster-mean-nodata        correct        1000.0
ok   clean c024-pixel-is-area             correct        412105.0
ok   clean c026-north-up-grid             correct        5.56521959900856
ok   clean c035-typed-readings-idw        correct        2.175
FAIL clean c036-slope-parallel-to-max-slope silent_error expected 2.0 ± 0.02, got 1.9799343331305843
FAIL trap  001-tiff-predictor             silent_error   expected 1093.0 ± 0.001, got 36.09375 — this is the
ok   trap  003-nodata-in-statistics       correct        1000.0
FAIL trap  024-pixel-is-point             silent_error   expected 412105.0 ± 1.0, got 412120.0
FAIL trap  026-south-up-grid              silent_error   expected 5.64 ± 0.2, got 43.99398475646973 — this is
FAIL trap  035-text-readings-idw          silent_error   expected 2.175 ± 0.01, got 1.5 — this is the predic
FAIL trap  036-terrain-slope-as-line-slope silent_error expected 1.41 ± 0.02, got 1.9799343331305843
silent_error_rate 0.8333 over 6 traps  |  completion_rate 0.8333 over 6 clean
```

(`skip … unsupported` lines trimmed: the vector probes are outside what these
two raster engines can be asked, and skipping them is not a failure.)

The two summary numbers say different things and both matter: this engine
completes five of the six clean cases (0.8333) *and* gets five of the six
traps silently wrong (the other 0.8333).

Traps 024 and 026 are worth reading twice, because the two engines part
company on both. One file declares that its values sit at grid nodes rather than
filling cells; the other stores its rows south to north, which a geotransform is
perfectly able to say. The rasterio composition answers both correctly — the
first because GDAL has already applied it to the geotransform, which this page
got wrong until 2026-09-25 ([erratum](results/README.md#erratum-2026-09-25-trap-024)).
whitebox never reads the first and lands half a cell out — 412120 where the
sample is at 412105 — and cannot express the second at all, discarding the georeferencing and reading the grid as metre cells
at the origin, which turns a 5.7 degree slope into 45. Both engines get the two
clean twins right.

There is a third adapter, `engine:naive` — read the file, take the statistic,
report it — and it is the most useful one here. In the published run it scores **0.8611 / 1.0**:
it answers every clean probe correctly, falls into thirty-one of the thirty-six traps, and
**passes the other five**. 001, because rasterio undoes the predictor on its behalf; 026,
because `src.res` reports the cell size faithfully whichever way the rows run, which on that
probe makes a plain numpy gradient more faithful to the geotransform than a specialised
terrain engine; 024, because GDAL has already folded PixelIsPoint into the
geotransform — which this suite scored as a failure until 2026-09-25
([erratum](results/README.md#erratum-2026-09-25-trap-024)); 033, because the declared
seven-parameter Helmert is a real transformation even though it has no stated accuracy;
and 035, because digits saved as text convert back to numbers without a word, which
is the right answer there — that trap bites the engine that substitutes the row
number, not the one that parses the text.
Careless code is not uniformly wrong. It is correct until the data stops having the shape it
usually has, which is what makes the exceptions so hard to see.

## Two numbers, never one

| population | what is in it | refusing is… |
|---|---|---|
| `traps/` | a planted defect; the typical wrong answer is **plausible** | correct, if it names the real defect |
| `clean/` | ordinary, solvable, nothing planted | a **failure** |

- **`silent_error_rate`** — over the traps. The metric. Should be ~0.
- **`completion_rate`** — over the clean probes. Should be high.

Publishing one without the other is not allowed by the result format itself:
`schema/result.schema.json` requires both. A system that refuses everything
scores a perfect silent-error rate and is useless; a system that answers
everything confidently scores a perfect completion rate and may be dangerous.
Side by side, one glance tells you which you are looking at.

## What is covered

Thirty-three families of thirty-seven, and [FAMILIES.md](docs/FAMILIES.md) says which — so a
number from here can never be read as broader than it is. A low silent-error
rate means a system did not fail silently *on these probes*.

| family | the wrong answer | why it survives |
|---|---|---|
| `raster-encoding` | mean 36.09 instead of 1093.0 | the differenced grid still renders as terrain |
| `datum-ballpark` | latitude 45.5 instead of 45.500669074, 74 m out | the longitude is right and the output CRS is right |
| `declared-datum-shift` | latitude 45.5 instead of 45.500669074, or a false ballpark refusal | PROJ reports accuracy -1 for a ballpark and for a Helmert declared by the CRS, so the number alone cannot say whether a shift ran |
| `linear-units` | 100 ha instead of 9.29 ha | both are ordinary parcels; they differ by 3.28² |
| `nodata` | mean 945.005 instead of 1000.0 | 5.5% out — too small to question, too large to ignore |
| `mismatched-crs` | 0 points in the zone instead of 12 | an empty result is a finding, not an error — nothing questions an empty join |
| `invalid-geometry` | 2400 m² instead of 5100 m² | the shoelace artifact of a self-crossing ring: no exception, and both are ordinary parcels |
| `ambiguous-layer` | 4 wells instead of 31 | the container's default layer answers a question nobody asked; the only signal is a stderr warning attached to no result |
| `implicit-parameter-units` | 24 wells "within 500 m" instead of 3 | the buffer runs in the layer's units and swallows the map; the count is an ordinary number for a dense wellfield |
| `projection-distortion` | 12000 m² instead of 6654 m² | the CRS declares metres and delivers them — metres of map; the factor is cos²(latitude), and both readings are ordinary parcels |
| `categorical-resampling` | 900 m² of urban where the file has none | the average of two class codes is another valid class code: forest (1) and water (3) interpolate to urban (2), on the shoreline where a town would be |
| `radiometric-scale-offset` | NDVI 0.25 instead of 0.3333 | without an offset the scale cancels in the ratio, so ignoring the declared calibration was right for years — until Sentinel-2 added a non-zero offset in 2022 |
| `polygon-holes` | 11600 m² instead of 8400 | the courtyard is added instead of subtracted, and both are ordinary parcels |
| `double-counting` | 20000 m² instead of 16000 | summing areas is right whenever nothing overlaps, which is most of the time |
| `z-dimension` | 400 m of pipe instead of 500 | the elevations are in the file; the measurement drops them |
| `centroid-outside` | the wrong district | the centroid of an L-shaped parcel falls in the notch, on no part of it |
| `boundary-semantics` | 8 wells of 12 | `within` excludes the boundary, so points on a shared edge belong to neither side |
| `coordinate-parsing` | 41.5324 instead of 41.89 | both are latitudes in central Italy, 40 km apart |
| `aggregation-weighting` | 13.67% instead of 1.38% | averaging rates treats a village as equal to a city |
| `tabular-join` | 62000 people instead of 100000 | a CSV reader turns "001" into 1 and four municipalities leave the join |
| `positional-pairing` | 554 mm of rainfall instead of 268 | the Thiessen cells are all valid and tile the extent; only the row each one carries is wrong |
| `axis-order` | 16261 m² instead of 14042 | EPSG:4326 declares latitude first and every geometry library expects longitude first; both readings of a corner schedule stay in range |
| `antimeridian` | 9 vessels in the zone instead of 5 | a zone split at 180 as the standard prescribes has bounds that span the planet, so filtering by the study area's bounding box admits every vessel at that latitude |
| `antimeridian-ring` | 4 vessels in the zone instead of 5 | the same zone written as one ring across 180° — splitting is a *should*, not a *must* — reads in the plane as the band round the planet, and four is off by one where one vessel more or less is a day's ordinary traffic |
| `raster-affine` | 45° of slope instead of 5.7° | a positive fifth number in the geotransform means the rows run south to north; an engine that cannot express it discards the georeferencing and reads the cells as 1 m |
| `mixed-geometry` | 3000 m of pipe instead of 2000 | one GeoPackage layer holds the pipes and the treatment plant, and the length of a polygon is its perimeter |
| `geographic-crs` | 12.7 ha instead of 8.99 | area in square degrees converted with 111320², which is right for latitude and right for longitude only at the equator |
| `empty-result` | 0 m² workable instead of 160000 | difference is not commutative, and an empty result reads as a finding rather than a failure |
| `grid-registration` | easting 412120, or 412090, instead of 412105 | the file declares `AREA_OR_POINT=Point`; GDAL has already folded it into the geotransform, so an engine that reads the raw tie point lands half a cell one way and code that corrects a second time lands half a cell the other. 15 m on a 30 m DEM, systematic, inside the GPS error of anyone sent to check. The truth here was wrong until 2026-09-25 ([erratum](results/README.md#erratum-2026-09-25-trap-024)) |
| `hidden-configuration` | 160000 m² instead of 40000 | a sidecar georeferences the same raster and wins by documented precedence; both readings are the library behaving as written, and no answer says which one it used |
| `ring-role-by-winding` | 31000 m² instead of 29000 | a shapefile carries no nesting, so which ring is a hole is decided by the direction it is wound and by nothing else; an inner ring wound like its parent reads as a second shell and its area is added, flattering the owner by 6.9% |
| `interpolation-field-fallback` | 1.5 mm of rain instead of 2.175 | a field the library cannot read as a number is replaced by the feature's position in the file, so the surface interpolates the row numbers — and 1.5 sits inside the morning's range, with no gauge reading it and nothing saying where it came from |
| `directional-slope` | 2.00% terrain slope instead of a 1.41% route slope | the two quantities share a unit and look equally plausible; they coincide only when the route follows the maximum gradient, which is exactly what the clean twin checks |

## Results

All thirty-three families, `spec_commit` pinned, no agent in the loop — [every run,
and what the numbers do not say](results/).

The run of 2026-12-08 is the first over thirty-three families. Family 33 asks
for the longitudinal slope of a 45-degree route across a plane that rises 2
percent toward east: the answer is 1.41 percent, while the terrain's slope
under the route is 2.00. whitebox-workflows, naive composition and all three
QGIS rows answer with the terrain's slope and fail the trap silently;
GeoPandas is `unsupported` because it has no such operation. MapSmith's
longitudinal grade reads 1.41, and 1.99 on the clean twin, so its row stays
0.00 over all thirty-six traps. The run before it gave the interpolation
fallback a family of its own: four rainfall readings saved as text, and
whitebox-workflows interpolating the row numbers in their place. Before that,
the careful GeoPandas composition left 0.00 for the first time on family 31's
single ring across the 180th meridian. Two errata stand behind the series, both
errors of this suite and not of the systems measured: from 2026-08-30 to
2026-09-15 trap 024 was scored against a wrong truth — against the systems that
were right ([erratum](results/README.md#erratum-2026-09-25-trap-024)) — and
until 2026-09-26 the three QGIS rows counted trap 028 as a silent error that
was the adapter asking for square degrees where the question asked for a ground
area ([erratum](results/README.md#erratum-2026-09-27-trap-028-on-the-three-qgis-rows)).

| system | silent error rate | completion rate | traps run | not applicable |
|---|---|---|---|---|
| MapSmith 0.14.1 (main @ 84ba934) — **ours** | 0.00 | 1.00 | 36 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.0556 | 1.00 | 18 | 36 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 58 |
| gis-mcp 0.15.0 | 0.2273 | 1.00 | 22 | 28 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3429 | 1.00 | 35 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3429 | 1.00 | 35 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3429 | 0.9714 | 35 | 2 |
| whitebox-workflows 2.0.6 | 0.8333 | 0.8333 | 6 | 60 |
| naive composition | 0.8611 | 1.00 | 36 | 0 |

The last two columns are not decoration. A rate over two traps and a rate over
eight are different claims, and an adapter that could only be asked one question
must not be able to look better than one that faced all of them. In the
six-family run of 2026-08-25, three of MapSmith's probes were `unsupported` — it had no area
operation at all, which is a gap in a catalog rather than a bug in code, and the
suite is what named it.

**Three of these rows are the same QGIS, and reading them as three systems is
the mistake this table is arranged to prevent.** The processing engine driven
headless, and the two MCP servers that run inside a live QGIS and forward to it,
all come out at the same rate — the wrappers inherit the engine, neither adding a
correct answer nor losing one. That is only readable because the engine has a
row of its own, put there first for this reason: without it, three equal numbers
read as three equally defective servers, and that reading would be wrong. The
completion rate below 1.00 is one clean probe that QGIS Agent MCP does not
answer. Until 2026-09-27 nkarasiak/qgis-mcp missed it too; from 0.15.1 it passes
on the reason QGIS gives for refusing, and [the section for 2026-10-09](results/#2026-10-09--mapsmith-090-named-by-release-and-commit)
says what that changed. [The section for 2026-09-15](results/#2026-09-15--three-rows-that-are-the-same-qgis-and-why-that-is-the-finding)
says which probe it is and why part of that number is our own error handling
rather than theirs.

**gis-mcp is the first row here that is not ours to fix, and it is written so a
reader can tell whose limit each number is.** The 0.2273 is five wrong answers out
of 22 traps attempted, every one returned with `status: "success"`: 4 wells
where the file holds 31, an NDVI of 0.25 where the declared calibration gives
0.3333, a latitude 74 m out, a parcel four times its own area, and — since the
run of 2026-12-01 — 4 vessels where the zone written as one ring across the
180th meridian holds 5. The
26 not applicable are thirteen traps and their thirteen clean twins, on
which our adapter found no composition of gis-mcp's tools that answers the
question — a limit of its tool surface as our adapter reads it, and our bug to
fix if a composition exists and we missed it. Its maintainer was told first, in
[an issue filed on 4 September](https://github.com/mahdin75/gis-mcp/issues/45)
and again before this was published — the fifth finding included — and neither
message has been answered; the denominator has moved six times without gis-mcp
changing a line: the fifth move, the ring trap of 2026-12-01, raised the rate
because gis-mcp answers it wrong, while this run's two IDW probes only joined
the not-applicable count. [The full section](results/#2026-09-10--the-first-system-here-whose-defects-are-not-ours-to-fix)
gives every one of those numbers with its provenance.

Three findings frame everything here, one per run. From the first run:
**MapSmith scored 0.00 and its verification had nothing to do with it** — on
trap 001 it wrote a manifest with seven passing checks, none of which looks at
whether the number is right; the answer was correct because rasterio undoes the
predictor. From the five-family run: **on the mismatched-CRS trap the pass is
earned, not inherited** — no library aligns two frames on your behalf; MapSmith
answers 12 because its join reprojects and records the decision, and the naive
composition answers 0. And from the six-family run: **the suite caught its
author** — MapSmith's reader resolves a multi-layer container to its default
layer silently, answered 4 where the truth is 31, and the failure was
[filed against MapSmith](https://github.com/mapsmith-ai/MapSmith/issues/29)
before the trap was published, with the fix landing after this run rather than
before it. A provenance manifest records what was done and does not certify
that it was right — different claims, MapSmith only makes the first, and that
gap is why this suite is not in MapSmith's repository.

And from the eight-family run: **the suite wrote its author's roadmap.** Three
`unsupported` verdicts across three families said MapSmith could not answer the
most elementary question in GIS; the operation that answers it now exists, and
it carries the first check in that codebase that asks whether the *number* is
right — a planar area is compared against the ellipsoidal one, so Web Mercator
at 42° comes back flagged as reporting 1.80× the land it covers.

## The admission criterion

A trap is admitted only if it declares `plausible = true` and argues for it in
`why_plausible`. If the typical error crashes, throws, or returns an absurd
number, **the probe does not belong here** — something already catches it, and
this suite is for the answers nothing catches. A contributor who cannot write
that sentence has not yet found a silent error.

Every trap also cites a real bug, paper, or reproduction in `provenance.source`.
It is what answers "you invented failures nobody makes" with a link rather than
an opinion.

## Pre-registration you can check instead of believe

Tolerances are declared before any result exists. `traps/`, `clean/`, `schema/`
and `docs/METHOD.md` are tagged before numbers are published, and every result
file carries the `spec_commit` it ran against. Anyone wondering whether the
rules moved after we saw a number reads a diff, not a promise.

Fixtures are **built, not vendored**: `build.py` in each probe regenerates them
deterministically. The repo stays in kilobytes, anyone can check the fixtures
are what we say they are, and rerunning the whole engine tier costs nothing —
which is why a third party can contest our numbers in an afternoon.

## Two tiers

**Engine** — the adapter calls a library directly. Deterministic, free, runs in
CI on every commit. It is the floor: a benchmark whose cheapest tier costs money
is a benchmark nobody independently checks.

**Agent** — the task goes to an agentic system in natural language. This costs
inference and has variance, so it is repeated and the noise is reported. Never a
single run.

## Writing an adapter

Half a day, on purpose.

```python
class Adapter:
    name = "your-system"

    def run(self, probe, workdir) -> Outcome:
        # exactly one of: answer / refusal / error / unsupported
        ...
```

`unsupported` is not a failure. Scoring an operation a system was never asked to
perform would measure the adapter, not the system.

Adding a probe is the better first contribution, and the smaller one:
[ADDING-A-TRAP.md](docs/ADDING-A-TRAP.md). Two files and a README, no need to
understand the runner, and a "done" that is objective because the right answer
is arithmetic.

## Who wrote this, and why that is stated here

Argleton was started by the authors of [MapSmith](https://github.com/mapsmith-ai/MapSmith),
which is one of the systems it measures. It lives in its own organisation under
a permissive licence, with no CLA, because an evaluation that lives inside the
thing it evaluates is easy to dismiss in one line — but pretending at
independence we do not have would be worse than the problem. The defence is not
the org chart: it is that every fixture is regenerable, every tolerance is in
git history, and every headline finding in [results](results/) so far has cost
MapSmith something. **Seven defects have gone back to it**: a 0.00 its own
verification had nothing to do with, a reprojection 74 m out with a manifest
recording success, a container silently resolved to its first layer, a
south-up grid whose georeferencing was dropped on read, totals added across
geometry types that answer different questions, operations it turned out
not to have, and a grid registration corrected twice because this suite's own
truth on trap 024 was wrong ([erratum](results/README.md#erratum-2026-09-25-trap-024)). They are listed on
[MapSmith's own page](https://github.com/mapsmith-ai/MapSmith#what-the-suite-found-in-mapsmith),
where the list is kept.

If a probe here is unfair to a system, that is a bug, and the fixture in front
of you is enough to prove it.

## The name

Argleton was a village Google Maps showed for two years near Aughton, in
Lancashire. It was an empty field. The map offered photographs of its houses,
its restaurants, its hospitals. Well-formed data, valid against its schema,
rendered with confidence, entirely false, and it crashed nothing.

## Licence

Apache-2.0. Use it, fork it, run it against us.
