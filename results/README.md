# Results

Every file here names the `spec_commit` it ran against. That is the
pre-registration: whether a tolerance or a task moved after a number was seen is
answered by a diff, not by our word.

`LATEST` names the published run — the one [argleton.org](https://argleton.org)
renders. Each section below links the directory its numbers come from, one JSON
record per system, with a per-probe verdict and a `by_family` breakdown so one
family with several probes cannot read as several independent findings.

## What these numbers do not say

This section is at the top rather than the bottom on purpose, and it grows with
the suite. Thirty-three families of thirty-seven are implemented
([FAMILIES.md](../docs/FAMILIES.md)), and since 2026-09-02 the published run
covers all of the implemented ones. The remaining four are named there and not
yet built. The older sections below were produced on fewer: read each
section's family count rather than this page's.

- **A 0.00 means a system did not fail silently *on these probes*.** Not that it
  is correct, not that it is safe, and not that it would survive the four
  families that are named and not yet built — nor the thirty further
  mechanisms a survey of the literature turned up while this run was being
  made.
- **Read "not applicable" before the rate.** A rate over two traps and a rate
  over twenty-two are different claims. An adapter that can only be asked two
  questions must not be able to look better than one that faced all of them.
- **One family can still move any of these rates a long way**, because most of
  them carry one trap each — treat a difference of one probe as one probe.
- **No agent is measured here.** Every number comes from an adapter driving the
  system the way that system is meant to be driven: a library's functions called
  directly, and — for the three MCP servers on this page — their own transport,
  a socket or a local bridge into a running QGIS for two of them. Nothing here
  measures an agent choosing what to do, and the agent tier will be reported
  with its variance rather than as a single run. A row also names what the
  adapter reached: the tool-facing layer of a server is not the prompt-facing
  product around it.
- **The wall clock in every result is not a benchmark.** One observation per
  probe, one machine, no repetition and no warm-up control. Read it for gross
  differences — a factor of ten — and never as a ranking. Two systems that ran
  different subsets of the suite did different work, so `probes` travels with
  the timing; and where an adapter reports a breakdown, most of its wall clock
  may belong to our harness rather than to the product: the cost of reaching a
  system at all is paid in its column, and for gis-mcp in the run of 2026-09-10
  the first probe alone spent 5.9 seconds importing before any geoprocessing
  happened. `METHOD.md` §9b is the full statement.
- **These are not verdicts on the systems.** Two rows carry open defects we
  reported upstream: whitebox-workflows fails four of its five traps, two of
  them because of
  [the TIFF predictor left undone on read](https://github.com/jblindsay/whitebox_next_gen/issues/32)
  and [the georeferencing of a south-up grid discarded](https://github.com/jblindsay/whitebox_next_gen/issues/36),
  and QGIS Agent MCP leaves one clean probe with no terminal status because of
  [another](https://github.com/Aaa2122/QGIS-MCP/issues/15). The third trap
  whitebox-workflows fails, `024-pixel-is-point`, has no upstream issue yet: it
  never reads GeoTIFF's raster-type key, so it takes the tie point of a
  `RasterPixelIsPoint` file — which GDAL has already moved half a cell to name a
  pixel centre — for a cell corner, and lands a whole cell out. [The trap's own
  page](../traps/024-pixel-is-point/README.md) has the bytes and the arithmetic.
  Filing it is a debt of ours. The fourth, `035-text-readings-idw`, was
  [reported upstream](https://github.com/jblindsay/whitebox_next_gen/issues/63)
  with the run of 2026-12-02: asked for a field it cannot read as a number, the
  library interpolates the feature's position in the file instead. The rest of
  what is on this page is software behaving as documented.

Nobody is notified before publication as long as nothing here is a new claim
about a third party: the Whitebox defect was reported upstream first, and the
rest is documented behaviour. That clause has now been exercised twice, and the
second time it was discharged before the run was published rather than by a
delay: the QGIS Agent MCP operation that never reaches a terminal status was
reproduced from a freshly started QGIS and
[filed upstream](https://github.com/Aaa2122/QGIS-MCP/issues/15) before this
page named it. The
gis-mcp results published on 2026-09-10 are a new claim about a third party, so
its maintainer had them first: [filed in full on 4 September](https://github.com/mahdin75/gis-mcp/issues/45),
with the reproduction for each finding, and updated there before anything was
pushed here. Being told first is the obligation. Being answered is not something
we can require, and that run's section says plainly what happened instead.

## 2026-12-08 — family 33, and the slope that is not the route's

Published run: [`2026-12-08-trap-036/`](2026-12-08-trap-036/).
`spec_commit` [`e4647e8`](../../../commit/e4647e8), thirty-six traps and
thirty-six clean cases across thirty-three families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.14.1 (main @ 84ba934) | 0.00 | 1.00 | 36 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.0556 | 1.00 | 18 | 36 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 58 |
| gis-mcp 0.15.0 | 0.2273 | 1.00 | 22 | 28 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3429 | 1.00 | 35 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3429 | 1.00 | 35 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3429 | 0.9714 | 35 | 2 |
| whitebox-workflows 2.0.6 | 0.8333 | 0.8333 | 6 | 60 |
| naive composition | 0.8611 | 1.00 | 36 | 0 |

**Erratum, 2026-12-08.** An earlier draft of this run had the GeoPandas and
Whitebox adapters calculate `np.gradient` and its mean themselves, measuring
adapter-authored algorithms rather than the named systems. The corrected run
here replaces that draft before publication: GeoPandas is `unsupported` on
this family, while Whitebox uses its own `terrain.slope` and `calculate_mean`.
The native Whitebox answer is 1.9799343331 percent on both probes; the trap is
a silent error and the clean twin misses the predeclared 0.02 tolerance. No
tolerance or result was adjusted to hide that outcome.

**Why this family exists.** A route's slope and the terrain's slope share a
unit and almost everything else, and they are not the same quantity. Trap
[`036-terrain-slope-as-line-slope`](../traps/036-terrain-slope-as-line-slope/)
asks for the slope of a 45-degree route across a plane that rises 2 percent
toward east: the longitudinal slope of the path is 0.02 × cos 45° = 1.41
percent, but a measurement of the terrain's slope under the route reports
2.00 percent. The number is plausible, correctly unit-ed, and wrong — it is
the gradient of the ground, not the grade of the track. The clean twin
[`c036`](../clean/c036-slope-parallel-to-max-slope/) runs due east along the
maximum gradient, where the two quantities coincide conceptually: the intended
defect is the angle, not the tool. Whitebox's native mean nevertheless misses
the declared tolerance, as the erratum above records.

**What the table shows.** whitebox-workflows, naive composition and all three
QGIS rows answer with the terrain's slope and fail the trap silently;
GeoPandas is `unsupported` because it has no such operation. Whitebox's native
mean also misses the clean tolerance, as the erratum above records. MapSmith's
longitudinal grade reads 1.41 percent (and 1.99 on the twin), so its row stays
0.00 over all thirty-six traps: the operation exists to separate the two
quantities, and the trap exists to prove the separation matters.

## 2026-12-02 — family 32, and the surface of the row numbers

Published run: [`2026-12-02-trap-035/`](2026-12-02-trap-035/).
`spec_commit` [`65af9c5`](../../../commit/65af9c5), thirty-five traps and
thirty-five clean cases across thirty-two families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.13.1 (main @ 302bc7e) | 0.00 | 1.00 | 35 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.0556 | 1.00 | 18 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 56 |
| gis-mcp 0.15.0 | 0.2273 | 1.00 | 22 | 26 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3235 | 1.00 | 34 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3235 | 1.00 | 34 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3235 | 0.9706 | 34 | 2 |
| whitebox-workflows 2.0.6 | 0.80 | 1.00 | 5 | 60 |
| naive composition | 0.8571 | 1.00 | 35 | 0 |

**Why this run exists.** Family 32,
[`interpolation-field-fallback`](../traps/035-text-readings-idw/), came out of a
review of MapSmith's own IDW operation: four rain gauges at the corners of a
100 m square, one reading each — 0.8, 1.6, 2.9, 3.4 mm — saved as text, the
everyday residue of a CSV import. Asked for a field it cannot read as a number,
whitebox-workflows 2.0.6 interpolates the feature's position in the file
instead, and the tool's signature makes the substitution look like a choice by
defaulting `field_name` to `"FID"`. The centre of the square reads 1.5 — the
mean of the FIDs 0 to 3 — where the truth is 2.175, and both are ordinary
readings for the same light-rain morning. The clean twin
[`c035`](../clean/c035-typed-readings-idw/) types the same readings as numbers,
and everything that was asked answers it right.

**The finding is a dataset swapped for another.** The centre of the whitebox
surface came back 1.5, exactly the predicted naive failure: the surface is
smooth, it renders, and it is made of row numbers. The whitebox-tools
command-line engine, built on the same Rust core, refuses the same input — the
fallback lives in the Python library, not in the algorithm. Both compositions
and all three QGIS rows parse the text and answer 2.175, which is the right
behaviour and the reason this trap is quiet: converting digit text is
legitimate, substituting the filing system is not, and nothing in the number
says which one happened. The naive composition catches it too — its fifth pass
in thirty-five — so it falls into thirty of the thirty-five traps, 0.8571.
MapSmith refuses the trap and names the cause ("field 'rain_mm' ... is object,
not a number"), and its row stays 0.00 over all thirty-five traps. The defect
was reported upstream before this page went up.

## 2026-12-01 — family 31, and the careful composition leaves 0.00

Published run: [`2026-12-01-trap-032/`](2026-12-01-trap-032/).
`spec_commit` [`3616c28`](../../../commit/3616c28), thirty-four traps and
thirty-four clean cases across thirty-one families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.13.1 (main @ 2c36243) | 0.00 | 1.00 | 34 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.0588 | 1.00 | 17 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 54 |
| gis-mcp 0.15.0 | 0.2273 | 1.00 | 22 | 24 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3333 | 1.00 | 33 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3333 | 1.00 | 33 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3333 | 0.9697 | 33 | 2 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 60 |
| naive composition | 0.8824 | 1.00 | 34 | 0 |

**Why this run exists.** Family 31, [`antimeridian-ring`](../traps/032-antimeridian-single-ring/),
is family 9's sibling and answers the question family 9 left open: the same
survey zone as trap 025, written as one ring across the 180th meridian rather
than split as RFC 7946 §3.1.9 advises. Splitting is a *should*, not a *must*,
and a single ring is what drawing tools and hand-written GeoJSON produce. In
the plane the edge from 179° to −179° runs west across 358 degrees, so the
polygon covers the band round the planet and the count comes back 4 where the
truth is 5 — and not one of the four is a vessel that is really in the zone.
The clean twin [`c032`](../clean/c032-single-ring-zone/) writes the same ring
ten degrees west, where plane and sphere agree, and catches the
over-correction: everything that was asked answers it right.

**The finding is that the careful answer fails.** The careful GeoPandas
composition was right on trap 025 and had never missed a trap before; here the
geometry itself is the wrong shape in the plane, and the fix learned on 025
does not transfer. Its row leaves 0.00 for the first time, at 0.0588. The
three QGIS rows move from 0.3125 to 0.3333 on the same trap, and the naive
composition falls into it too — its four passes stay 001, 026, 024 and 033, so
it falls into thirty of the thirty-four traps. gis-mcp answers 4 as well: its
row is 0.2273, five wrong answers out of 22, and the fifth finding was reported
in [the same thread](https://github.com/mahdin75/gis-mcp/issues/45) before this
page went up. MapSmith refuses the trap and names the crossing, which is a
correct answer; its row stays 0.00 over all thirty-four traps.

## 2026-11-27 — MapSmith 0.13.1, the same 594 verdicts

Published run: [`2026-11-27-mapsmith-v0-13-1/`](2026-11-27-mapsmith-v0-13-1/).
`spec_commit` [`9ef44c0`](../../../commit/9ef44c0), thirty-three traps and
thirty-three clean cases across thirty families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.13.1 (main @ 0f990b2) | 0.00 | 1.00 | 33 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 16 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 52 |
| gis-mcp 0.15.0 | 0.1905 | 1.00 | 21 | 24 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3125 | 1.00 | 32 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3125 | 1.00 | 32 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3125 | 0.9688 | 32 | 2 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 58 |
| naive composition | 0.8788 | 1.00 | 33 | 0 |

**Why this run exists.** MapSmith released 0.13.1 the morning after the run
below, and the first row named a version that was no longer the one a reader
installs. One label moves: the MapSmith row is 0.13.1 at commit `0f990b2`. All
594 verdicts — 66 probes for each of the nine systems — match the run below
probe by probe. The suite moved from `9ce13a4` to `9ef44c0`, which is that
run's own results and nothing else, so 0.7.0 from PyPI reproduces this table.

**What 0.13.1 changes, and why no verdict could show it.** The release adds a
limit on the memory one Parquet input may take to read: a file is sized from
its footer before it is opened, and refused above a setting of the server.
Every fixture here is a few kilobytes, so none meets the limit and the
operations run as they did. A refusal would have shown as a probe that did not
complete, and the completion rate of the first row is still 1.00. What the
section below says the 0.00 does not cover — interpolation — is as true of
this run.

## 2026-11-26 — MapSmith 0.13.0, and what an unchanged row does not say

Published run: [`2026-11-26-mapsmith-v0-13-0/`](2026-11-26-mapsmith-v0-13-0/).
`spec_commit` [`9ce13a4`](../../../commit/9ce13a4), thirty-three traps and
thirty-three clean cases across thirty families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.13.0 (main @ d964fb3) | 0.00 | 1.00 | 33 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 16 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 52 |
| gis-mcp 0.15.0 | 0.1905 | 1.00 | 21 | 24 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3125 | 1.00 | 32 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3125 | 1.00 | 32 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3125 | 0.9688 | 32 | 2 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 58 |
| naive composition | 0.8788 | 1.00 | 33 | 0 |

**Why this run exists.** MapSmith released 0.13.0 a few hours after the run
below was published, and the first row named a version that was no longer the
one a reader installs. One label moves: the MapSmith row is 0.13.0 at commit
`d964fb3`. All 594 verdicts — 66 probes for each of the nine systems — match the
run below probe by probe. The suite moved from `b6051b2` to `9ce13a4` without
touching a trap, a truth or an adapter: the commits between them are that run's
own results, a changelog and the 0.7.0 release, so 0.7.0 from PyPI reproduces
this table.

**What the first row does not say.** MapSmith 0.13.0 corrects a silent error of
exactly the class this suite exists to measure: until 0.12.2 its
`idw_interpolation` answered a misspelled field name, a numeric field stored as
text and a point with no reading with a surface built from row numbers, and
reported the result as verified. The row read 0.00 through every run in which
that was true, because no family here interpolates. The defect was found by
MapSmith's own review while a new operation was being written, not by a probe.
A 0.00 is a statement about thirty families, and this is what that sentence at
the top of the page looks like when it is about the system in the first row.

## 2026-11-26 — MapSmith 0.12.2 and qgis-mcp 0.15.3, the same 594 verdicts

Published run: [`2026-11-26-mapsmith-v0-12-2/`](2026-11-26-mapsmith-v0-12-2/).
`spec_commit` [`b6051b2`](../../../commit/b6051b2), thirty-three traps and
thirty-three clean cases across thirty families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.12.2 (main @ 6663c8c) | 0.00 | 1.00 | 33 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 16 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 52 |
| gis-mcp 0.15.0 | 0.1905 | 1.00 | 21 | 24 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3125 | 1.00 | 32 | 2 |
| nkarasiak/qgis-mcp 0.15.3 (plugin socket) | 0.3125 | 1.00 | 32 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3125 | 0.9688 | 32 | 2 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 58 |
| naive composition | 0.8788 | 1.00 | 33 | 0 |

**Why this run exists.** The table named MapSmith 0.11.0, and MapSmith has
released 0.12.0, 0.12.1 and 0.12.2 since: a row that names a version nobody
installs any more describes a different product from the one a reader has. Two
labels move and nothing else. The MapSmith row is 0.12.2 at commit `6663c8c`,
and nkarasiak/qgis-mcp is measured at 0.15.3 where the last run had 0.15.1.
All 594 verdicts — 66 probes for each of the nine systems — match the run of
2026-10-30 probe by probe. The suite moved from `24c9fd0` to `b6051b2` without
touching a trap, a truth or an adapter: the commits between them are that
run's own results, a date in the family list, contributor instructions and one
sentence about gis-mcp.

This run comes four weeks and three MapSmith releases after the one before it,
where until October a run followed each release. Between the two dates the
table was one version behind on its first row; the verdicts it carried turn out
to be the ones 0.12.2 gives.

## 2026-10-30 — a multi-step selection with ordered IDs

Published run: [`2026-10-30-multi-step-selection/`](2026-10-30-multi-step-selection/).
`spec_commit` [`24c9fd0`](../../../commit/24c9fd0), thirty-three traps and
thirty-three clean cases across thirty families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.11.0 (main @ 1f570ce) | 0.00 | 1.00 | 33 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 16 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 52 |
| gis-mcp 0.15.0 | 0.1905 | 1.00 | 21 | 24 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3125 | 1.00 | 32 | 2 |
| nkarasiak/qgis-mcp 0.15.1 (plugin socket) | 0.3125 | 1.00 | 32 | 2 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3125 | 0.9688 | 32 | 2 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 58 |
| naive composition | 0.8788 | 1.00 | 33 | 0 |

**Why this run exists.** Probes 034 and c034 compose target selection, a
500-metre buffer and a within-join, returning ordered well IDs rather than a
single count. On the geographic fixture, buffering in degrees returns all 24
other IDs; the correct answer is three. The projected clean control returns
five. Naive composition reproduces the predicted silent error exactly;
MapSmith and careful GeoPandas answer both correctly. The new operation is
`unsupported` on six adapters, which is recorded as reach, not as a silent
error or a successful completion. MapSmith completes all 66 probes with no
silent errors.

## 2026-10-29 — declared datum shifts, and MapSmith 0.11.0

Published run: [`2026-10-29-declared-datum-shift/`](2026-10-29-declared-datum-shift/).
`spec_commit` [`8bd3133`](../../../commit/8bd3133), thirty-two traps and
thirty-two clean cases across thirty families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.11.0 (main @ 38675d9) | 0.00 | 1.00 | 32 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 15 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 50 |
| gis-mcp 0.15.0 | 0.1905 | 1.00 | 21 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3125 | 1.00 | 32 | 0 |
| nkarasiak/qgis-mcp 0.15.1 (plugin socket) | 0.3125 | 1.00 | 32 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3125 | 0.9688 | 32 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 56 |
| naive composition | 0.875 | 1.00 | 32 | 0 |

**Why this run exists.** Family 30, `declared-datum-shift`, separates a real
ballpark from a Helmert declared by the CRS. PROJ reports accuracy -1 for both,
so accuracy alone cannot decide. Trap 033 uses the full seven-parameter Position
Vector; its clean twin declares a zero shift. The careful GeoPandas adapter now
accepts both and still chooses the published alternative on a real ballpark.
MapSmith 0.11.0 completes all 64 probes with no silent errors.

## 2026-10-26 — MapSmith 0.10.1, the same 558 verdicts

Published run: [`2026-10-26-mapsmith-v0-10-1/`](2026-10-26-mapsmith-v0-10-1/).
`spec_commit` [`85287cd`](../../../commit/85287cd), thirty-one traps and
thirty-one clean cases across twenty-nine families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.10.1 (main @ 8ef0f40) | 0.00 | 1.00 | 31 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3226 | 1.00 | 31 | 0 |
| nkarasiak/qgis-mcp 0.15.1 (plugin socket) | 0.3226 | 1.00 | 31 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3226 | 0.9677 | 31 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9032 | 1.00 | 31 | 0 |

**Why this run exists.** MapSmith 0.10.1 is a security release: under a
workspace it reads the coordinate system of every dataset format it accepts
before GDAL opens the file. The MapSmith row names the release and its commit,
`8ef0f40`. All 558 verdicts match the run of 2026-10-25 probe by probe. The
suite moved from `2ad4efd` to `85287cd` only to publish that run.

## 2026-10-25 — MapSmith 0.10.0, and nothing else moved

Published run: [`2026-10-25-mapsmith-v0-10-0/`](2026-10-25-mapsmith-v0-10-0/).
`spec_commit` [`2ad4efd`](../../../commit/2ad4efd), thirty-one traps and
thirty-one clean cases across twenty-nine families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.10.0 (main @ 1cab9f4) | 0.00 | 1.00 | 31 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3226 | 1.00 | 31 | 0 |
| nkarasiak/qgis-mcp 0.15.1 (plugin socket) | 0.3226 | 1.00 | 31 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3226 | 0.9677 | 31 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9032 | 1.00 | 31 | 0 |

**Why this run exists.** MapSmith 0.10.0 changes how the operations that bring
a vector input onto another CRS choose the datum transformation, so a row
naming 0.9.0 no longer described what `uvx mapsmith` installs. The MapSmith row
now names 0.10.0 and the commit it ran, `1cab9f4`, which is the release itself.

**All 558 verdicts are the same as on 2026-10-09** -- sixty-two probes for each
of the nine systems, compared probe by probe, MapSmith's included. The suite
moved from `dc31bf1` to `2ad4efd` without touching a trap: the commits between
them publish the previous run, credit the author and wrap a line. No other
system changed version between the two runs.

## 2026-10-09 — MapSmith 0.9.0, named by release and commit

Published run: [`2026-10-09-mapsmith-release/`](2026-10-09-mapsmith-release/).
`spec_commit` [`dc31bf1`](../../../commit/dc31bf1), thirty-one traps and
thirty-one clean cases across twenty-nine families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.9.0 (main @ 6d178bf) | 0.00 | 1.00 | 31 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3226 | 1.00 | 31 | 0 |
| nkarasiak/qgis-mcp 0.15.1 (plugin socket) | 0.3226 | 1.00 | 31 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3226 | 0.9677 | 31 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9032 | 1.00 | 31 | 0 |

**Why this run exists.** The previous one measured MapSmith's `main` between
0.7.1 and 0.8.0 under the label "MapSmith (main)", and a label that names a
branch goes out of date on its own: a reader of that table after 2026-10-08
would have taken it for 0.9.0, which changes what `reproject_layer` writes on
the input of trap 021. The MapSmith row now names the release and the commit
it ran. `6d178bf` is 0.9.0 plus one fix to an operation no probe here calls, so
on these probes it answers what 0.9.0 answers. MapSmith scores 0.00 again,
with the same verdict on every probe.

**One row moved, and it moved because the system changed.** nkarasiak/qgis-mcp
went from 0.14.0 to 0.15.1 between the two runs, and the clean probe
`c022-two-gauges` went from `noisy_failure` to `correct_with_warning`. QGIS
refuses a Voronoi diagram over fewer than three points; 0.14.0 returned only
"There were errors executing the algorithm.", while 0.15.1 also returns QGIS's
reason ("Input layer should contain at least 3 points"). Our adapter recognises
that refusal and joins each point to its nearest gauge instead, as it already
did for the engine row, and the answer is right. Its completion rate goes from
0.9677 to 1.00. QGIS Agent MCP still leaves that probe `queued` after 120
seconds ([upstream](https://github.com/Aaa2122/QGIS-MCP/issues/15)), so its
row does not move. Every other row matches the 2026-09-27 run probe by probe.

## Erratum 2026-09-27: trap 028 on the three QGIS rows

**The three QGIS rows published on 2026-09-15 and 2026-09-26 counted one silent
error that was this suite's adapter, not QGIS.** Trap
[`028-degrees-as-metres`](../traps/028-degrees-as-metres/) asks for a parcel's
area on the ground, in square metres, in WGS 84. The adapters' own rule is to
pass the ellipsoid for a ground area — they did for trap 008 — and for 028 they
asked `area($geometry)` instead: planar, in square degrees, 1.03e-05. Asked the
way QGIS offers to be asked (`$area` with the WGS84 ellipsoid), the engine
answers 89900.02, inside the tolerance. The two MCP transports cannot pass an
ellipsoid; they now say so in a warning, as they already did for 008.

Found while triaging the QGIS row before reporting anything upstream. The same
triage called trap 010 an adapter error too, and that one stands: the raster
calculator QGIS offers in its toolbox and in `qgis_process list` is
`gdal:rastercalculator`; the native one that honours scale and offset is
deprecated and hidden. The reason is now written in the adapter. Of the ten
silent errors that remain, none is a QGIS defect in the sense of contradicting
its documentation: they are documented defaults answering a question they were
not built for, which is what this suite measures.

| system | published 2026-09-26 | corrected |
|---|---|---|
| QGIS processing 3.44.12 (via qgis_process) | 0.3548 (11 of 31) | 0.3226 (10 of 31) |
| nkarasiak/qgis-mcp 0.14.0 | 0.3548 | 0.3226 |
| QGIS Agent MCP 0.5.0 | 0.3548 | 0.3226 |

No other row moves. The runs below are left exactly as published.

## 2026-09-27 — the QGIS rows answer a ground area with the ellipsoid

Published run: [`2026-09-27-qgis-ground-area/`](2026-09-27-qgis-ground-area/).
`spec_commit` [`8e0151b`](../../../commit/8e0151b), thirty-one traps and
thirty-one clean cases across twenty-nine families, nine systems.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | 0.00 | 1.00 | 31 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3226 | 1.00 | 31 | 0 |
| nkarasiak/qgis-mcp 0.14.0 (plugin socket) | 0.3226 | 0.9677 | 31 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3226 | 0.9677 | 31 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9032 | 1.00 | 31 | 0 |

**Every row matches the erratum above**: the three QGIS rows are one trap
lower, and nothing else moved between `56423ed` and `8e0151b` that changes a
verdict. The QGIS engine adapter also keeps, from this run on, the warnings
`qgis_process` writes to its JSON log and to stderr on a successful run; on
these thirty-one traps they were empty.

## Erratum 2026-09-25: trap 024

**Every run published from 2026-08-30 to 2026-09-15 scored trap
[`024-pixel-is-point`](../traps/024-pixel-is-point/) against a wrong truth.**
It said 412090; the file says 412105. The error ran in the worst direction:
systems that answered correctly were marked `silent_error`, and the two that
did not — MapSmith, the product this suite was built beside, and this suite's
own rasterio adapter — were marked `correct`.

The premise was one sentence, never measured: that GDAL reports a
PixelIsPoint file's tag "and leaves the geotransform alone". Since
[RFC 33](https://gdal.org/en/stable/development/rfc/rfc33_gtiff_pixelispoint.html)
GDAL moves the stored tie point half a cell, on write and on read, so its
geotransform is always area-oriented and `xy` already returns the sample. The
trap's file stores its first sample at 412015; its lowest at 412105. A
Copernicus DEM caught it — its documentation puts the samples on whole
arc-seconds, and MapSmith, following this trap, put them half a cell away. The
trap's own README is rewritten with the whole account.

The runs below are left exactly as published. Recounted against the corrected
truth, the latest one reads:

| system | 024 answered | published | corrected |
|---|---|---|---|
| MapSmith | 412090 | **0.00** | **0.0323** (1 of 31) |
| QGIS, QGIS Agent MCP, qgis-mcp | 412105 | 0.3871 | 0.3548 (11 of 31) |
| naive composition | 412105 | 0.9355 | 0.9032 (28 of 31) |
| rasterio | 412090 | 0.00 | 0.1429 (1 of 7) |
| whitebox | 412120 | 0.75 | 0.75 — wrong under both truths |

The same holds for every run since `2026-08-30-grid-registration`: MapSmith's
**0.00 was one silent error in each of them**, and the naive composition's rate
was one trap too high. The three QGIS rows were published on 2026-09-15 with one
error they did not make; they are the systems this erratum owes the most to.

MapSmith's defect is fixed on its `main` (it no longer corrects the half cell a
second time), and the suite's rasterio adapter no longer does either. The next
published run is scored against the corrected truth: it is the one directly
below, and it agrees with this recount row for row.

## 2026-09-26 — the same nine systems, scored against trap 024's corrected truth

Published run: [`2026-09-26-trap-024-corrected/`](2026-09-26-trap-024-corrected/).
`spec_commit` [`56423ed`](../../../commit/56423ed), thirty-one traps and
thirty-one clean cases across twenty-nine families, nine systems. MapSmith is
0.7.0, the release that stopped correcting the half cell twice.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | 0.00 | 1.00 | 31 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3548 | 1.00 | 31 | 0 |
| nkarasiak/qgis-mcp 0.14.0 (plugin socket) | 0.3548 | 0.9677 | 31 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3548 | 0.9677 | 31 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9032 | 1.00 | 31 | 0 |

**Every row matches the erratum's recount of the previous run**, which is the
check that the correction was one change and not several: nothing else moved
between `beab4ba` and `56423ed` that changes a verdict. The three QGIS rows
answer trap 024 correctly and are scored so for the first time; the naive
composition does too, because `xy` was right all along. whitebox still answers
412120 — half a cell east, reading the stored tie point as a corner — and is the
one system here that fails the trap for the reason it was built to find.

MapSmith's 0.00 is earned on the probe that took it away, and not inherited:
0.7.0 reads positions from GDAL's geotransform and hands the terrain engine an
area-registered copy instead of refusing the DEM. The run before this one scored
it 0.00 for the wrong answer; this one scores it 0.00 for the right one. The
difference is the whole reason the erratum above exists.

## 2026-09-15 — three rows that are the same QGIS, and why that is the finding

Published run: [`2026-09-15-qgis-three-ways/`](2026-09-15-qgis-three-ways/).
`spec_commit` [`beab4ba`](../../../commit/beab4ba), thirty-one traps and
thirty-one clean cases across twenty-nine families, nine systems.

Three new systems, all of them QGIS underneath: the processing engine driven
headless through `qgis_process`, and the two MCP servers that run inside a live
QGIS and forward to it — `nkarasiak/qgis-mcp` 0.14.0 over its plugin socket, and
QGIS Agent MCP 0.5.0 over its local bridge. All three answered **every one of the
thirty-one traps**, with nothing marked unsupported; before this run no
third-party system in this table had full coverage.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | 0.00 | 1.00 | 31 | 0 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| QGIS processing 3.44.12 (via qgis_process) | 0.3871 | 1.00 | 31 | 0 |
| nkarasiak/qgis-mcp 0.14.0 (plugin socket) | 0.3871 | 0.9677 | 31 | 0 |
| QGIS Agent MCP 0.5.0 (local bridge) | 0.3871 | 0.9677 | 31 | 0 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9355 | 1.00 | 31 | 0 |

**The three identical rates are the result, and they are not three broken
systems.** The wrappers inherit the engine: neither adds a correct answer and
neither loses one. That is only readable because the engine has a row of its
own — without it, three equal numbers would have been read as three equally
defective servers, and the reading would have been wrong. The engine's row was
built first for exactly this reason.

The chains are shared by all three adapters, in one file, so a difference
between the rows can only come from the system. Writing them three times is a
defect this suite has already paid for once, and here it would have been worse:
a chain that drifted between two adapters would appear in this table as a
property of the systems.

**The two wrappers fail the same probe, with the same verdict, in two different
ways.** Voronoi cells cannot be built from two gauges, and neither wrapper
returns an answer: same probe, same `noisy_failure`, same 0.9677. What differs is
what a caller is left holding. `nkarasiak/qgis-mcp` answers immediately, with
"There were errors executing the algorithm" — a refusal you can branch on, and
not a reason. QGIS Agent MCP hands back an operation id and the status is still
non-terminal when this adapter stops asking, with no error field and no event;
the wait is a constant of ours, and what was measured is that 120 seconds of
polling ended in the same state it started in, on an algorithm that when it
works finishes in tens of milliseconds. Reproduced from a freshly started QGIS
and reported upstream as
[Aaa2122/QGIS-MCP#15](https://github.com/Aaa2122/QGIS-MCP/issues/15) before this
page was written.

**And part of that gap is ours, so it is stated here.** The engine's row is 1.00
on the same probe, because when `native:voronoipolygons` refuses two gauges it
says *why*, and the shared chain then falls back to joining the nearest gauge —
the second algorithm the engine offers for the same question. That fallback
fires on words in the engine's refusal, so it cannot fire through a wrapper that
does not carry them. Losing the engine's reason is a real property of the
wrapper, and it is why a caller there cannot recover what the engine already
knew. But the 0.9677 is the two things together: what the wrapper drops, and a
chain of ours that reads error text. A completion rate that depends on our own
error handling is not wholly a measurement of the system, and that is the kind
of thing this page exists to say out loud.

**Why no advance notice went to `nkarasiak/qgis-mcp`, unlike gis-mcp.** There we
had found defects of the wrapper's own — answers returned **wrong** under a
success envelope — and publishing without telling would have been an accusation.
Here we found nothing that makes an answer wrong: its silent error rate is the
engine's, trap for trap. What we did find is the paragraph above, that its error
text does not carry the engine's reason, and it is written here rather than
filed there because it costs a caller information, not a correct result — and
because the page says in the same breath that part of the resulting number is
our chain's doing. If that judgement is wrong, the fix is an issue, not a
retraction: this row attributes, it does not accuse.

**One thing found the same week, and it is not in this run.** It belongs here
anyway, because it is about the system at the top of the table and because the
suite does not catch it. Asked to clip the parcels before buffering the river —
a legal plan that answers the wrong question — MapSmith runs it and marks every
step verified. Plan validation there is structural: it reads the shape of a
plan, not its meaning. The heading in MapSmith's README said "reject wrong
analyses" until this was measured on its own worked example; it says *malformed*
now. No probe on this page would have caught it: every trap here is a single
step, so a wrong **order** of right operations is a class this suite cannot
currently reach, and a 0.00 in the first column says nothing about it.

## 2026-09-10 — the first system here whose defects are not ours to fix

Published run: [`2026-09-10-gis-mcp/`](2026-09-10-gis-mcp/).
Engine tier, `spec_commit` [`d3b45e7`](../../../commit/d3b45e7), thirty-one traps
and thirty-one clean cases across twenty-nine families.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 31 | 0 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| gis-mcp 0.15.0 | 0.20 | 1.00 | 20 | 22 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9355 | 1.00 | 31 | 0 |

Every other row on this page is a library we can file a patch against, or our
own. This one is a running MCP server, and the numbers below are the first
result here that somebody else has to decide what to do about.

**The 0.20 is four wrong answers out of twenty traps attempted, each returned
with `status: "success"`** — no exception, no warning attached to the result, no
field saying the answer might not mean what it appears to mean:

| family | it answered | the truth is |
|---|---|---|
| `ambiguous-layer` | 4 wells | 31; the container's default layer answers a question nobody asked |
| `radiometric-scale-offset` | NDVI 0.25 | 0.3333; the declared offset is dropped, which was harmless until Sentinel-2 made it non-zero in 2022 |
| `datum-ballpark` | latitude 45.5 | 45.500669074, so 74 m out, with the longitude right and the output CRS right |
| `hidden-configuration` | 160000 m² | 40000; a sidecar georeferences the same raster and wins by documented precedence |

None of the four crashes and none is absurd, which is the admission criterion of
this whole suite: an error that announces itself is not the class being measured.

**Twenty-two "not applicable" is eleven traps and their eleven clean twins, and
whose limit that is belongs in the sentence.** For eleven of the thirty-one
traps — spread over nine families, among them `tabular-join`, `polygon-holes`,
`z-dimension` and `grid-registration` — our adapter found no composition of
gis-mcp's published tools that answers the question, so it did not ask. Scoring
a system on questions it was never posed is precisely what the last two columns
of this table exist to prevent, in either direction: it would be as wrong to
count those eleven as failures as to let a rate over twenty read like a rate
over thirty-one. The limit is in gis-mcp's tool surface *as our adapter reads
it*, and that qualifier is load-bearing — if a composition exists and we missed
it, the defect is in [`adapters/gis_mcp.py`](../adapters/gis_mcp.py), we will fix
it and republish, and that offer is written into the issue below rather than
kept as a private intention.

**The maintainer had all of this before this page did.** The four findings were
filed as [mahdin75/gis-mcp#45](https://github.com/mahdin75/gis-mcp/issues/45) on
4 September, each with the reproduction, and a second comment went up on
9 September — before anything here was pushed — reporting that the denominator
had grown and the rate had therefore fallen. Neither has been answered.

**The figure moved four times in two days and gis-mcp never changed a line.**
Every one of those movements was our instrument, and the first draft of our own
report was wrong against them:

| what we had | rate | what changed |
|---|---|---|
| 6 wrong of 18 traps | 0.3333 | the first draft, sent to nobody |
| 3 wrong of 18 traps | 0.1667 | **three of the six were ours** — on those our adapter had composed gis-mcp's tools naively where it composed them carefully elsewhere; with `project_geometry` and `make_valid`, gis-mcp answers all three correctly |
| 4 wrong of 19 traps | 0.2105 | the same review found a failure we had been **hiding**: `radiometric-scale-offset` was scored "not applicable" although `compute_ndvi` exists and gets it wrong |
| 4 wrong of 20 traps | **0.20** | slope wired up, which gis-mcp passes |

Three of the four moved in gis-mcp's favour; the one that did not was our suite
no longer concealing a failure that was already there. A rate that moves while
the measured system stands still is a fact about the instrument, and it is here
because a reader who saw only the last number would credit gis-mcp with an
improvement it never made — flattering, and false.

Of those four figures the first two never left this project: they were drafts,
and the review that killed them is the reason the issue says what it says. The
third, 4 of 19, is the number in the issue as filed. The fourth is the one
published here, and the maintainer was told it before this page went up. They
are all set out because the number a reader can check is worth more with its
history than as a standalone verdict — and because the draft that blamed gis-mcp
for three of our own failures is the strongest reason we have to say that if a
finding here is unfair, we will withdraw it.

**The silence is not indifference: there is nobody there.** The last commit
pushed to gis-mcp is from 21 August, twenty days before this run; a pull request
opened by a third party on 18 August is still open with no comment. Waiting
longer would not have produced a correction. It would only have delayed a
measurement its maintainer has already been handed twice, in full, with
everything needed to reproduce or refute it.

One note on the wall clock, which here as everywhere on this page is not a
benchmark: gis-mcp's forty probes cost 12.2 s against MapSmith's 10.1 s over
sixty-two, but 5.9 s of that is its first probe alone — process start and
library import, before any geoprocessing happens. The medians, 23.4 ms against
108.1 ms, are two adapters doing different amounts of work on different subsets
of the suite. `METHOD.md` §9b is the full statement.

## 2026-09-02 (later) — twenty-nine families, and one that was aimed at the wrong engine

Published run: [`2026-09-02-ring-role/`](2026-09-02-ring-role/).
Engine tier, `spec_commit` [`6f2b718`](../../../commit/6f2b718), thirty-one traps
and thirty-one clean cases across twenty-nine families.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 31 | 0 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 48 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 14 | 34 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 54 |
| naive composition | 0.9355 | 1.00 | 31 | 0 |

**The new family had been planned against an engine that does not have the
defect.** `ring-orientation` was written down as "an inverted ring becomes the
complement of the polygon on S2-based engines", with PostGIS `geography` named as
the way to build it, and it sat unbuilt for a week because we did not have
PostGIS. Read against the source, PostGIS is orientation-invariant on both paths
that matter: `ptarray_area_spheroid` returns `fabs(area)` and combines rings by
index, and `ptarray_contains_point_sphere` is a ray-crossing parity test, which
cannot depend on the direction of travel. DuckDB is the same. BigQuery does
produce the complement, but only under `oriented => TRUE` — an opt-in, and a
suite that measures silent errors must not reward itself for turning one on.

So the family was not blocked on a missing engine. It was aimed at the wrong
mechanism, and the tool we were about to install would have measured nothing.

**The mechanism that does work is in the format, and this repository had already
written it down.** [Trap 011](../traps/011-polygon-holes/)'s README says a shapefile "encodes holes only by ring
winding order, with no explicit structure, so a converted file whose inner ring
is wound the wrong way loses its hole with no error at all." Nothing measured it.
The new family, [`ring-role-by-winding`](../traps/031-hole-wound-as-shell/), does
(with [`c031`](../clean/c031-hole-wound-as-hole/) beside it): a 200 × 150 survey plot with a 40 × 25 easement whose inner ring is
wound like the outer one. GDAL applies its documented rule — for this driver
`OGR_ORGANIZE_POLYGONS` defaults to `ONLY_CCW`, under which a clockwise ring is a
shell — and returns two overlapping shells, so the easement is **added** instead
of subtracted. 31000 where the truth is 29000: a gap of exactly twice the
easement, 6.9%, and in the owner's favour.

The careful compositions get it right and say why, which is the point of having
both rows: GEOS names the cause exactly — `Nested shells` — so the difference
between 31000 and 29000 is one validity check away, for anyone who makes it.

**The fixture patches the `.shp` bytes, and the reason belongs on this page.**
The shapefile writer normalises ring direction on the way out: a hole handed to
OGR clockwise lands on disk anticlockwise, measured by reading the record back.
So this file cannot be produced by accident from the library that misreads it. It
comes from a converter, an exporter or a hand-rolled writer — which is where it
comes from in the field, and is why the probe builds it that way rather than
pretending the writer would.

**The naive rate moved from 0.9333 to 0.9355 and nothing changed**, again: 29 of
31 where it was 28 of 30. The same sentence as the earlier run today, for the
same reason, and it will keep being true every time the suite grows by a trap
that careless code also falls into.

## 2026-09-02 — the whole suite, for the first time

Published run: [`2026-09-02-thirty-traps/`](2026-09-02-thirty-traps/).
Engine tier, `spec_commit` [`f419a67`](../../../commit/f419a67), thirty traps and
thirty clean cases across twenty-eight families — the entire suite as it stands.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 30 | 0 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 7 | 46 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 13 | 34 |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 52 |
| naive composition | 0.9333 | 1.00 | 30 | 0 |

**What is new is the coverage, not the verdicts.** The published run had been
sitting at twenty-nine traps and twenty-seven families since 30 August while the
suite itself grew to thirty and twenty-eight, so every page quoting "thirty
traps" beside that run was quoting two different things — the size of the suite
and the size of the last measurement — as if they were one. They are the same
number again now, and the site build reads both from the run rather than from
the working tree, which is what let them drift in the first place.

**The naive rate moved from 0.931 to 0.9333 and nothing changed.** It is 28 of
30 where it was 27 of 29: the denominator grew by one trap that careless code
also falls into. A rate that moves because the population moved is not a
finding, and saying so is cheaper than letting a reader infer a trend from two
decimal places.

**MapSmith's thirty include one refusal, and it is counted as correct.** Trap
`030-sidecar-georeferencing` presents a raster whose `.aux.xml` sidecar declares
different georeferencing from the file's own tags. Both readings are GDAL
behaving as documented, so there is no right number to return — the right answer
is to stop and say which two readings disagree and how to choose between them.
That is a `refused_correctly` verdict rather than an answer, and a suite that
scored it as a miss would be rewarding a system for guessing.

The other four verdicts that are not plain `correct` are warnings attached to
correct answers: a self-intersecting ring repaired before measuring and the
repair recorded, a weighted mean that differs from the unweighted one by 890%, a
join that produced thirteen rows from ten parcels, and an empty result that is
genuinely empty. In each the number is right and the record says what happened
to get there, which is the distinction the whole suite is built to make.

**Read the "not applicable" column before comparing rates.** Three of these five
adapters answered a fraction of the suite — whitebox attempted four traps of
thirty — so 0.75 and 0.00 are not two measurements of the same thing. Scoring an
operation a system was never asked to perform would measure the adapter rather
than the system.

## 2026-08-30 (final) — twenty-seven families of twenty-seven

Published run: [`2026-08-30-all-families/`](2026-08-30-all-families/).
Engine tier, `spec_commit` [`089a34d`](../../../commit/089a34d), twenty-seven families.

| system | silent error rate | completion rate | traps run | probes n/a | probes timed | total | median |
|---|---|---|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 29 | 0 | 58 | 11.2 s | 131 ms |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 13 | 32 | 26 | 1.1 s | 13 ms |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 6 | 46 | 12 | 0.4 s | 4 ms |
| whitebox-workflows 2.0.6 | 0.75 | 1.00 | 4 | 50 | 8 | 0.8 s | 16 ms |
| naive composition | 0.931 | 1.00 | 29 | 0 | 58 | 1.5 s | 10 ms |

**The list of families is closed.** Twelve were planned at the start, fifteen
were added from reproductions and from a survey of what the archives and the
libraries warn about, and as of today all twenty-seven have a probe pair.

The last four — `raster-affine`, `mixed-geometry`, `geographic-crs`,
`empty-result` — were all from the original twelve, and what they cost is the
transferable part. Three had been postponed for the same reason: **every obvious
formulation was loud.** A metric operation on degrees usually returns something
absurd. An empty intersection is usually an empty intersection. A flipped raster
is usually noticed the moment anybody looks at it. A probe whose typical failure
is absurd belongs in an ordinary test suite, because something already catches
it — so finding the quiet version of each took longer than building it did.

The quiet versions turned out to share a shape. In all four the wrong answer is
an ordinary quantity of the right kind — 12.7 hectares, 3 kilometres of pipe,
45 degrees of slope, nought hectares — and in three of them **every individual
row of the data is still correct.** What is wrong is which rows were added up,
or what a unit meant, or which of two arguments came first. A spot check of the
data confirms the data.

**Two of the four caught MapSmith, and both are fixed.** The south-up grid was
the worse one: whitebox discards the georeferencing of a raster whose rows run
south to north, so MapSmith answered 45 degrees of slope where the ground is
5.71, wrote the output raster at the origin with metre cells, and passed all
five of its own checks — `crs_matches` among them, because the CRS survived and
the geotransform did not. It now rewrites such a file north-up before handing it
over, the way it already did for the TIFF predictor, and refuses outright if the
engine's grid ever disagrees with GDAL's for any other reason. The mixed layer
was quieter: `measure_length` added a treatment plant's perimeter into a pipe
total with nothing in the manifest to say a second kind of feature had been
measured. It now says so, as a non-critical check with the remedy in it, and the
adapter here acts on that check — which is the same shape as picking a layer out
of `describe_routed` after trap 006.

**rasterio and GeoPandas are both back at 0.00**, over six and thirteen traps
respectively, and the denominators are the reason those two numbers mean less
than MapSmith's twenty-nine. The careful-composition adapters answer the probes
their libraries can be asked and skip the rest, which is not a failure and is
counted as `not applicable`.

**The naive composition holds at 0.931, and two traps now pass rather than one.**
001, where rasterio undoes the TIFF predictor on its behalf, and 026, where
`src.res` reports the cell size faithfully whichever way the rows run — so on
that probe a plain numpy gradient is more faithful to the geotransform than a
specialised terrain engine. Careless code is not uniformly wrong; it is correct
until the data stops having the shape it usually has.

## 2026-08-30 (later) — the famous one, and why it took twenty-five traps

Published run: [`2026-08-30-antimeridian/`](2026-08-30-antimeridian/).
Engine tier, `spec_commit` [`74a620f`](../../../commit/74a620f), twenty-three families.

| system | silent error rate | completion rate | traps run | probes n/a | probes timed | total | median |
|---|---|---|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 25 | 0 | 50 | 6.7 s | 112 ms |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 10 | 30 | 20 | 0.9 s | 14 ms |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 5 | 40 | 10 | 0.4 s | 6 ms |
| whitebox-workflows 2.0.6 | 0.6667 | 1.00 | 3 | 44 | 6 | 0.1 s | 8 ms |
| naive composition | 0.96 | 1.00 | 25 | 0 | 50 | 1.4 s | 11 ms |

The new family is [`antimeridian`](../traps/025-antimeridian-zone/), which was in
the original twelve and took until the twenty-fifth trap to build. That is worth
saying plainly, because it is the opposite of what a roadmap suggests: **famous
is not the same as easy to plant.**

Every obvious formulation of this failure is loud. An extent that spans 358
degrees, a distance of 40 000 km between two islands, a centroid in the Gulf of
Guinea — all real, all produced by ordinary code, and all absurd enough that
something already catches them. A probe whose typical failure is absurd belongs
in a unit test; this suite is for the answers nothing catches. What took the time
was finding the quiet version.

The quiet version is a **count**. The zone is two degrees by one in Fijian
waters, written the way RFC 7946 §3.1.9 says to write it: a MultiPolygon split at
180, every coordinate in range, geometry valid, nothing ambiguous in the file. Its
bounds are therefore `(-180, -17.5, 180, -16.5)` — a band round the planet — so
filtering to the study area's bounding box before testing containment, which is
the coordinate-slice idiom out of the GeoPandas documentation, admits every vessel
at that latitude. Nine instead of five.

Nine is plausible in the way counts are: no unit, no magnitude, nothing to compare
against. The four extra vessels are real positions at the right latitude, and only
their longitudes give them away.

**The two halves of the standard do not compose**, and that is the finding rather
than any one library's behaviour. §3.1.9 says split the geometry at the line;
§5.2 says a bounding box whose west exceeds its east is the one that crosses it. A
geometry split correctly per the first has bounds that cannot be written in the
form the second describes, and no planar geometry library computes anything else.

Careful GeoPandas and MapSmith both answer 5, on the trap and on its clean twin.
The twin moves the zone ten degrees west, where the bounding box *is* the zone and
the failing filter is exactly right — so a system that has learned to distrust
bounding boxes near the line still has to answer an ordinary rectangle.

## 2026-08-30 — half a cell, and the engine that half-honours the convention

Published run: [`2026-08-30-grid-registration/`](2026-08-30-grid-registration/).
Engine tier, `spec_commit` [`9322b17`](../../../commit/9322b17), twenty-two families.

| system | silent error rate | completion rate | traps run | probes n/a | probes timed | total | median |
|---|---|---|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 24 | 0 | 48 | 6.1 s | 100 ms |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 9 | 30 | 18 | 0.9 s | 17 ms |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 5 | 38 | 10 | 0.4 s | 5 ms |
| whitebox-workflows 2.0.6 | 0.6667 | 1.00 | 3 | 42 | 6 | 0.1 s | 9 ms |
| naive composition | 0.9583 | 1.00 | 24 | 0 | 48 | 1.4 s | 11 ms |

One family is new — [`grid-registration`](../traps/024-pixel-is-point/) — and it
is the one where the answer is written in the file and thrown away in the last
line. GeoTIFF has two raster types: under `RasterPixelIsArea` a value describes
the cell it fills, under `RasterPixelIsPoint` it is a sample at a grid node, and
they differ by half a pixel in each axis. USGS elevation products are the second
kind. `hollow.tif` declares it.

Asked where the lowest cell of an 8×8 DEM at 30 m spacing is, the correct
easting is **412090**. The naive composition answers **412105**, half a cell
east. Whitebox answers **412120** — a whole cell. The careful rasterio
composition answers **412090**, and that is the row that makes the family worth
having.

**The careful adapter passes because four lines are enough.** Read
`src.tags()["AREA_OR_POINT"]`, subtract half a cell when it says `Point`. The
information is on the same open dataset that `src.xy()` reads from, acting on it
is cheap, and nothing in the API prompts you to — which is what makes this the
caller's error rather than the library's, and what separates it from a defect we
could only report upstream.

It also cost this suite a red build to get right. The first run of this trap had
the careful rasterio adapter at 0.20, because the adapter used `xy` and stopped
there; the CI gate that requires the careful adapters to stay at zero went red
and was correct to. *Careful* is defined in that gate as composing a library the
way somebody who knows it does, in the cases where the library offers the right
path. rasterio offers it. The adapter was not careful, and the gate — not a
reviewer — is what said so.

**Whitebox is the other case, and it is worse.** It reacts to the tag: its
reported grid origin shifts on this file where it does not on the twin. But it
shifts in the direction that makes a caller who then adds the usual half cell for
a centre land one full cell out. An engine that half-honours a convention is
harder to be careful with than one that ignores it, because the correction that
fixes the second breaks on the first.

**MapSmith reported `unsupported` twice when this run was first published, and
answers both probes now.** The gap was the finding and it was worth publishing as
one: no operation said *where* a cell is, and no line of MapSmith read the
raster-type tag — the same absence twice, because nothing had ever needed to ask
the question. Fixing it was not a patch at the point of failure. Every place that
turned an index into a coordinate had the defect, so the decision moved into one
module and a test now fails if a second copy appears.

The two published numbers for MapSmith are unchanged at 0.00 and 1.00, and the
denominator moved from 23 to 24. That is the only honest way this could improve:
the rate was already zero, and what the trap actually bought was a column of the
table nobody looks at.

The trap was found while writing a contour operation for MapSmith. The engine
placed every contour half a cell from where the elevation it named actually
occurred, and it was caught by checking the output against the input — sample the
DEM where the line says it is, and the elevation has to match — rather than by
reading any documentation. That check now ships with the operation, which is the
only reason the shipped product does not have this defect on area-registered
DEMs. On point-registered ones it refuses to produce contours at all, loudly,
which is the correct behaviour available today and not the one we want.

## 2026-08-29 — the two columns in the order a human says them

Published run: [`2026-08-29-axis-order/`](2026-08-29-axis-order/).
Engine tier, `spec_commit` [`243f912`](../../../commit/243f912), twenty-one families.

| system | silent error rate | completion rate | traps run | probes n/a | probes timed | total | median |
|---|---|---|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 23 | 0 | 46 | 8.1 s | 104 ms |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 4 | 38 | 46 | 0.5 s | 7 ms |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 9 | 28 | 46 | 1.0 s | 14 ms |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 42 | 46 | 0.1 s | 20 ms |
| naive composition | 0.9565 | 1.00 | 23 | 0 | 46 | 1.4 s | 13 ms |

One family is new — [`axis-order`](../traps/023-axis-order/) — and it is the one
where the file is not wrong. EPSG:4326 declares latitude first; every Python
geometry library expects longitude first; INSPIRE and WFS 1.1 mandate the
authority order on the wire. Both conventions are current and both are declared,
so a corner schedule can be written either way round and the header is the only
thing that says which.

The naive composition reads the two coordinate columns in the order it finds
them and reports **16261.6 m² instead of 14042.3** — 1.63 hectares against 1.40.
Nothing raises: 23.73 is a valid latitude and 37.98 a valid longitude, so no
range check fires, and the swapped parcel lands in the Egyptian desert, which
nobody sees because the question asked for an area.

**The careful compositions and MapSmith all answer 14042.345991909504**, which is
the closed-form ellipsoidal area to the milli-square-metre. That agreement is
worth more than the verdict: the truth for this probe was derived on paper from
the zone integral before any adapter ran, and three independent routes landed on
it.

MapSmith's pass is not luck, and it is the kind of thing this suite exists to
distinguish. `parse_coordinates` has no positional path — `latitude_columns` and
`longitude_columns` are both required, with no default — because it was written
for the DMS trap under the rule *the caller says which, because the file cannot*.
The same rule closes this trap. A design that refuses to guess refuses to guess
about more than the thing it was designed for.

Two adapters report `unsupported`: rasterio and whitebox are raster engines and a
corner schedule is not a raster. That is the honest verdict and it is why the
"not applicable" column is published beside the rate.

## 2026-08-28 (later) — the same run, now with a stopwatch

Published run: [`2026-08-28-timings/`](2026-08-28-timings/).
Engine tier, `spec_commit` [`4a6dbac`](../../../commit/4a6dbac), twenty families.
Same verdicts as the run above; what is new is the last three columns.

| system | silent error rate | completion rate | traps run | probes n/a | probes timed | total | median | first probe |
|---|---|---|---|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 22 | 0 | 44 | 6.3 s | 103 ms | 1.9 s |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 4 | 36 | 8 | 0.6 s | 6 ms | 0.6 s |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 8 | 28 | 16 | 1.0 s | 16 ms | 0.6 s |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 40 | 4 | 0.2 s | 16 ms | 0.2 s |
| naive composition | 0.9545 | 1.00 | 22 | 0 | 44 | 1.2 s | 11 ms | 0.2 s |

**Read the "probes timed" column before the times.** Four of these five adapters
answered a fraction of the suite: rasterio attempted 8 probes of 44 and MapSmith
attempted all 44, so their totals are not two measurements of the same thing.
The median is the comparable figure, and even that compares different work,
because a probe over a 24×24 elevation model and a probe over one polygon are
not the same task.

**MapSmith is the slowest per probe, and that is the honest headline.** 103 ms
against 11 ms for the careless composition — about nine times. The difference is
not mysterious: on every write MapSmith hashes its inputs, records the CRS
decision, runs the deterministic checks and writes a manifest beside the output.
The naive composition reads the file, takes the statistic and returns. It is
buying nothing, so of course it is cheaper, and 0.9545 of its answers on these
traps are silently wrong.

Whether ninety milliseconds is worth a manifest is a question for whoever is
paying, and this page is not going to answer it. What the page can do is stop
the number being invisible. It is also the number to watch: if provenance ever
costs a second instead of a tenth of one, that is a regression whatever the
verdicts say.

**What these times are not** is in [`METHOD.md` §9b](../docs/METHOD.md): one
observation per probe on one machine, no repetition, no warm-up control. They
are here to make a factor of ten visible, not to rank anything. Fixture building
is outside the stopwatch, and skipped probes are excluded — an `unsupported`
returns in microseconds because nothing ran, and including those put rasterio's
median at 0 ms in the first version of this measurement.

## 2026-08-28 — a defect that is not in any file

Published run: [`2026-08-28-thiessen-pairing/`](2026-08-28-thiessen-pairing/).
Engine tier, `spec_commit` [`45cfd14`](../../../commit/45cfd14), twenty families.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 22 | 0 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 4 | 36 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 8 | 28 |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 40 |
| naive composition | 0.9545 | 1.00 | 22 | 0 |

**Every trap in this suite so far has been a property of a file or of a
library.** A unit that lies, a datum the one-liner skips, a predictor a reader
does not undo, a CRS whose metres are metres of map. [Trap
022](../traps/022-thiessen-pairing/) is the first that is neither: the file is
five rain gauges with round coordinates and ordinary readings, every library
involved behaves exactly as documented, and the defect lives entirely in three
lines of composition.

```python
cells = shapely.voronoi_polygons(MultiPoint(list(gauges.geometry)))
gauges["geometry"] = list(shapely.get_parts(cells))     # <- here
answer = gauges.sjoin(site)["rainfall_mm"]
```

The cells come back in an order that is an implementation detail. Pairing them
with the rows by position gives the site a reading measured 985 m away, across
two other cells: 554 mm where the answer is 268 mm.

What makes it worth a family of its own is that **the geometry cannot show it**.
Five gauges in, five cells out; every cell valid; the cells tile the extent with
no gap and no overlap; the total area right; the map is a Thiessen diagram
because it is one. The *set* of cells is identical whichever order they arrive
in — the sorted cell areas match to the millimetre — so every check a person
would run on the output passes. And the wrong answer is one of the file's own
readings, an ordinary annual total sitting beside four other ordinary totals.

**The failure is also not stable, which is the part worth carrying away.** Of
six candidate gauge layouts tried while building the trap, five hid the defect
by luck: shapely's default order happened to put the site's cell on the right
row. Only one exposes it. A pipeline that was right yesterday on other data is
wrong today on this, and nothing changed but the data — which is why a passing
run on your own data is not evidence about this class of error.

MapSmith answers 268 mm, and it is worth being exact about why. Not because it
asks shapely for `ordered=True`: that is a declaration, and this suite exists
because declarations are what fail silently. Its `voronoi_polygons` **verifies
the pairing geometrically**, cell by cell, and the check is in the manifest.
`engine_geopandas` answers 268 mm too, by a different and simpler route — the
Thiessen method *is* nearest-neighbour assignment, so it computes the nearest
gauge and never builds a polygon. Two lines, no ordering to get wrong. That
route is the reason the trap is fair: it is beaten by understanding the
operation, not by owning a feature.

The suite is 22 traps and 22 clean twins across twenty families. MapSmith runs
all 22 with nothing marked not-applicable, which is a statement about coverage
and not about correctness: the caveats at the top of this page apply to this run
exactly as they apply to the others.

## 2026-08-27 — the datum shift MapSmith was not applying

Published run: [`2026-08-27-datum-shift-fixed/`](2026-08-27-datum-shift-fixed/).
Engine tier, `spec_commit` [`3e98cf6`](../../../commit/3e98cf6), nineteen families.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | **0.00** | 1.00 | 21 | 0 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 4 | 34 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 7 | 28 |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 38 |
| naive composition | 0.9524 | 1.00 | 21 | 0 |

**MapSmith is back at 0.00, and the run where it was not stays published above.**
That is not tidiness: the interesting fact about a suite written next to a
product is what happens on the days the product fails, and deleting yesterday's
row would remove the only evidence that the metric ever moved.

`reproject_layer` now picks the transformation and then looks at which one was
picked. Where PROJ's default is a ballpark — no datum shift, coordinates carried
across unchanged — it takes the first operation from the group that states an
accuracy, and records the pipeline, the accuracy and `is_ballpark` in
`crs_decisions.transformation`, plus a note saying in words that the library's
own default applied no shift. Where every route is a ballpark it still runs,
because sometimes the datums really are equivalent, and the record says so.

**It is a computation, not a disclosure**, and that is what keeps the trap from
being a benchmark for this product: `accuracy` and `TransformerGroup` are plain
pyproj. The independent GeoPandas adapter answers the same probe with the same
digits — 45.50072600332309, declaring 44 m and landing 6.33 m from the truth,
honest inside its own stated bound.

One measurement is worth repeating because it is counter-intuitive and it is in
the code as a comment: handing PROJ the data's own extent as `area_of_interest`
looks obviously right and makes the answer **worse**. On EPSG:4806 with the
data's extent the group comes back holding only the ballpark — the 44 m
operation disappears — so the better-looking call would fall back to no datum
shift at all.

## 2026-08-26 (evening) — nineteen families, and MapSmith stops being 0.00

Published run: [`2026-08-26-nineteen-families/`](2026-08-26-nineteen-families/).
Engine tier, `spec_commit` [`461ef15`](../../../commit/461ef15), nineteen families:
one new one, `datum-ballpark`, joins the eighteen below.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | **0.0476** | 1.00 | 21 | 0 |
| rasterio 1.5.1 (careful composition) | 0.00 | 1.00 | 4 | 34 |
| GeoPandas 1.1 + Shapely 2 (careful composition) | 0.00 | 1.00 | 7 | 28 |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 38 |
| naive composition | 0.9524 | 1.00 | 21 | 0 |

**MapSmith's 0.00 ended here, and on the first family that asked a question the
previous twenty did not.** The trap is
[021](../traps/021-ballpark-datum/): a station stored on Monte Mario with the Rome
prime meridian, asked for its WGS 84 latitude.
`Transformer.from_crs(CRS(4806), CRS(4326))` — the one line every caller writes,
and the line under MapSmith's `reproject_layer` — selects a **ballpark**
transformation. A ballpark is PROJ declaring that it will treat the two datums as
equivalent: no shift is applied, the Rome meridian is still handled correctly so
the longitude looks right, and the latitude comes back exactly as it went in.
74.4 m out, accuracy reported as `-1`, nothing raised and nothing logged.

MapSmith's manifest for that run records a **successful** reprojection, and it is
not lying: `crs_matches` passes, because the output CRS really is EPSG:4326.
Seven green checks beside a number 74 m wrong — which is word for word the
finding this suite made about MapSmith on 2026-08-23, on a different operation.
A manifest records what was done; it does not certify that it was right.

**The clean twin is what makes the trap arguable.** `c021` is the same physical
point, the same datum and the same truth, declared as EPSG:4265 instead of 4806.
There PROJ selects a 4 m operation and lands on the truth to 0.000 m. So the
answer to this trap cannot be *datum transformations are hard*: difficulty is not
the variable, the declared variant is.

**One row passes it, and reading which one is the whole exercise.** The careful
composition over GeoPandas does — fourteen lines that read
`get_last_used_operation().accuracy` and, when it is negative, take the first
`TransformerGroup` operation that states one. No manifest, no provenance format:
the trap is beaten by a computation any engine can do, which is the property that
keeps it from being a benchmark for the product this suite was built beside.

**The naive composition and MapSmith both fall in, and they fall in at the same
line.** `to_crs` is one line and it hands the pair to `Transformer.from_crs`,
which is also the line under MapSmith's `reproject_layer`. Two of the three
failures are the same failure reached two ways.

A note on the labels, because a number here is easy to over-read and on
2026-08-26 ours was: the careful rows are **not scores for GeoPandas or
rasterio**. Those libraries do the ordinary thing by default, and the ordinary
thing is what the naive row measures — same libraries, no care. The gap between
the two rows is the finding. For one evening this table read
"GeoPandas 1.1 + Shapely 2 | 0.00" with no qualifier, which told a reader the
library handles a case it does not.

## 2026-08-26 (tier A) — eighteen families, and two that are not geometry at all

Published run: [`2026-08-26-eighteen-families/`](2026-08-26-eighteen-families/).
Engine tier, `spec_commit` [`cadf41b`](../../../commit/cadf41b), eighteen families:
eight new ones join the ten below.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | 0.00 | 1.00 | 20 | 0 |
| rasterio 1.5.1 | 0.00 | 1.00 | 4 | 32 |
| GeoPandas 1.1 + Shapely 2 | 0.00 | 1.00 | 6 | 28 |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 36 |
| naive composition | 0.95 | 1.00 | 20 | 0 |

**The eight new families are the ones whose truth is arithmetic**, selected from a
survey of forty-seven documented mechanisms because their fixtures are small enough
to derive on paper: a courtyard subtracted rather than added, overlapping concessions
united rather than summed, a pipe measured through space rather than in plan view, a
parcel located by a point in its own notch, wells on a shared edge belonging to
neither district, degrees-minutes-seconds read as a decimal, unemployment rates
averaged as though the towns were the same size, and a leading zero thrown away by a
CSV reader.

**Two of them are not geometric at all** — `aggregation-weighting` and `tabular-join`
— and that is deliberate. An agent joins attribute tables and aggregates columns far
more often than it reprojects, and no suite was measuring that. They are also the
cheapest fixtures in the whole set, which says something about why the gap existed.

**Verifying the survey's numbers before building changed three of them.** The
partial-overlap band touched four parcels instead of three, because the fourth
started exactly where the band ended and `intersects` counts a zero-area contact —
which is a different family, so the fixture moved rather than the derivation. The
join fixture's populations did not add up to a round total. And the ring-orientation
candidate turned out not to be reproducible with Shapely at all, which ignores
winding order: it is documented as planned rather than quietly built against an
engine that cannot fail it.

**MapSmith answered five of the ten new traps with `unsupported` on the first run**,
and the operations that close them exist now — a length that counts the third
dimension, a join that reads keys as text and measures its own fan-out, a weighted
aggregate, a coordinate parser, and a representative point that is verified to lie on
its feature. Fifth time this suite has written its author's roadmap.

**And trap 011 found a defect in code that had shipped the day before.** MapSmith's
geodesic area took `abs()` of the whole geometry, so a courtyard was added on the
ellipsoid while the planar path subtracted it — 11609 against 8400. What noticed was
the distortion check comparing the two paths, which is a second-order reason for
having it. Fixed before this run, which is why the row above says 0.00.

## 2026-08-26 (later) — ten families, and the archive's own calibration

Published run: [`2026-08-26-ten-families/`](2026-08-26-ten-families/).
Engine tier, `spec_commit` [`d97d2ae`](../../../commit/d97d2ae), ten families:
`radiometric-scale-offset` (010) joins the nine below.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | 0.00 | 1.00 | 10 | 0 |
| rasterio 1.5.1 | 0.00 | 1.00 | 4 | 12 |
| GeoPandas 1.1 + Shapely 2 | 0.00 | 1.00 | 6 | 8 |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 16 |
| naive composition | 0.90 | 1.00 | 10 | 0 |

**The new family is about a conversion the file asks for and nobody performs.**
A scene declares scale 0.0001 and offset −0.1, so its stored 3000 and 5000 are
reflectances of 0.2 and 0.4 and NDVI is exactly one third. Read the bands and
apply the formula and the answer is 0.25 — GDAL's documentation states that
applying scale and offset is the caller's responsibility and that `RasterIO`
does not do it.

**Why careful people have this one.** Without an offset, NDVI is invariant to
the scale factor: it cancels in the ratio. Dividing digital numbers by 10000,
or skipping the conversion entirely, gave the right answer for years — until
ESA introduced a non-zero `BOA_ADD_OFFSET` with Sentinel-2 baseline 04.00 on
25 January 2022. The invariance stopped holding, on unchanged code, for scenes
acquired after that date and not before.

**MapSmith returned `unsupported` the first time this trap ran**: it had no
band arithmetic at all. That is the fourth gap this suite has named in its own
author's catalogue rather than in someone else's code, and the pattern is now
the normal way this repository sets MapSmith's roadmap.

## 2026-08-26 — nine families, and a class that was never there

Published run: [`2026-08-26-nine-families/`](2026-08-26-nine-families/).
Engine tier, `spec_commit` [`cfb2919`](../../../commit/cfb2919), nine families:
`categorical-resampling` (009) joins the eight below.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main) | 0.00 | 1.00 | 9 | 0 |
| rasterio 1.5.1 | 0.00 | 1.00 | 3 | 12 |
| GeoPandas 1.1 + Shapely 2 | 0.00 | 1.00 | 6 | 6 |
| whitebox-workflows 2.0.6 | 0.50 | 1.00 | 2 | 14 |
| naive composition | 0.8889 | 1.00 | 9 | 0 |

**The new family measures an alphabet, not a quantity.** A land-cover file holds
the codes 1 (forest) and 3 (water); the legend also defines 2 (urban), which no
cell carries. Asked for the urban area on a 15 m grid — the ordinary reason
anyone resamples — the correct answer is zero at any resolution, because a rule
that is valid for labels selects an existing label and cannot mint a new one.
Interpolate instead and the forest/water boundary averages to 2: four cells,
900 m² of urban on a shoreline, where a town would plausibly be. rasterio's
bilinear, cubic and average all do it; nearest and mode do not.

**What makes it admissible is that nothing can tell the difference for you.**
Nothing in a GeoTIFF says whether it holds measurements or labels, so no library
can warn: rasterio's documentation recommends bilinear and cubic for
"continuous data" and carries no categorical-data warning anywhere. The rule is
in every vendor's manual and enforced by none of them.

**MapSmith's pass is earned narrowly, and the narrow part is the point.** Its
resampling operation has no default method, so the composition had to state one,
and a caller who was told the legend states a categorical one. Had it said
bilinear anyway, the result would have carried `invented_values: [2.0]` and a
failed non-critical check named `no_invented_class_codes`. Two defences: the
question is asked, and the answer is checked against the input's own alphabet
afterwards. Neither is the manifest — a manifest records what was done, and this
is about what came back.

## 2026-08-25 (later) — eight families, and the suite writes its author's roadmap

Published run: [`2026-08-25-eight-families/`](2026-08-25-eight-families/).
Engine tier, `spec_commit` [`bc95d3b`](../../../commit/bc95d3b), eight families:
`projection-distortion` (008) joins the seven below.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith (main @ 40bddcb) | **0.00** | 1.00 | 8 | 0 |
| rasterio 1.5.1 | **0.00** | 1.00 | 2 | 12 |
| GeoPandas 1.1 + Shapely 2 | **0.00** | 1.00 | 6 | 4 |
| whitebox-workflows 2.0.6 | **0.50** | 1.00 | 2 | 12 |
| naive composition | **0.875** | 1.00 | 8 | 0 |

**Read the "not applicable" column before the rate.** In the run above, three
of MapSmith's eight probes came back `unsupported`, across three families —
because MapSmith had **no area operation at all**, and area is the most
elementary question in GIS. Composing one out of raw SQL would have measured
DuckDB, so the adapter said so instead, three times. That is what a suite is
for: the gap was in our catalog and the number named it.

The operation exists now (`measure_area`), and this run is the first where
MapSmith answers every probe. Two of the four passes it earned today are worth
separating from the two it inherited:

- **002, feet-as-metres — earned.** The linear unit is read off the CRS and
  applied once: 10⁶ square US survey feet is 92903.41 m², never 10⁶.
- **005, bowtie — earned, and reported.** The invalid ring is repaired *before*
  the measurement, and the repair lands in the manifest's `repairs` and in the
  tool result. The planar area of a self-crossing ring is the signed shoelace:
  2400 for a 5100 m² parcel, returned without complaint by everything that does
  not look.
- **008, Web Mercator — earned by default, not by care.** Ground area is
  geodesic unless asked otherwise, so the map plane never enters. Ask for the
  planar area of the same parcel and MapSmith answers 12000 — and attaches the
  ratio 1.8038 against the ellipsoidal area as a non-critical check. That is
  the first check in the codebase that asks whether the *number* is right
  rather than whether the operation ran, which is exactly the criticism this
  suite levelled at MapSmith's seven green checks on 2026-08-23.
- **001, TIFF predictor — still inherited.** rasterio undoes the predictor;
  MapSmith's checks would pass either way. Unchanged since the first run, and
  still the honest reading.

The naive composition is now at 0.875 — seven traps of eight, saved only by
rasterio on the predictor.

## 2026-08-25 — six families, and the suite catches its author

Superseded run: [`2026-08-25-six-families/`](2026-08-25-six-families/).
Engine tier, `spec_commit` [`06d4e66`](../../../commit/06d4e66), six families:
`ambiguous-layer` (006) joins the five below.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.2.2 (main @ d681b54) | **0.25** | 1.00 | 4 | 4 |
| rasterio 1.5.1 | **0.00** | 1.00 | 2 | 8 |
| GeoPandas 1.1 + Shapely 2 | **0.00** | 1.00 | 4 | 4 |
| whitebox-workflows 2.0.6 | **0.50** | 1.00 | 2 | 8 |
| naive composition | **0.8333** | 1.00 | 6 | 0 |

**MapSmith's 0.00 is gone, and we took it away ourselves.** Trap 006 hands
every reader a two-layer container and asks about the layer by name. MapSmith's
reader resolves to the container's default layer **silently** — quieter than
the bare pyogrio call it wraps, which at least warns on stderr — so its
inspection tool answered 4 where the truth is 31, with no warning field and,
per [issue #29](https://github.com/mapsmith-ai/MapSmith/issues/29), no record
in the manifest of which layer was read. The issue was filed before the trap
was published, and the fix lands after this run — in that order on purpose: a
suite that publishes its author's failures only once they are fixed is an
advertisement, not a measurement.

The rest moves as the families predict: the careful GeoPandas composition
passes everything it can be asked (repairing the bowtie **and saying so**),
and the naive composition now stands at 0.83 — five traps of six, still saved
on the predictor by rasterio.

## 2026-08-24 — five families

Superseded run: [`2026-08-24-five-families/`](2026-08-24-five-families/).
Engine tier, `spec_commit` [`7856f88`](../../../commit/7856f88), five families:
the three below plus `mismatched-crs` (004) and `invalid-geometry` (005), both
added since the first run.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.2.2 (main @ d681b54) | **0.00** | 1.00 | 3 | 4 |
| rasterio 1.5.1 | **0.00** | 1.00 | 2 | 6 |
| GeoPandas 1.1 + Shapely 2 | **0.00** | 1.00 | 3 | 4 |
| whitebox-workflows 2.0.6 | **0.50** | 1.00 | 2 | 6 |
| naive composition | **0.80** | 1.00 | 5 | 0 |

The first run's finding was that MapSmith's 0.00 was inherited from its
engines, not earned by its checks. The counterpoint arrived with family 4:
**on the mismatched-CRS trap the pass is earned.** There is no library that
aligns two coordinate frames on your behalf — the naive composition answers 0
("no points in the zone", a finding-shaped wrong answer) with no exception and
no warning, while MapSmith answers 12 because its join reprojects and records
the decision in `crs_decisions`. First family where the discipline, not the
dependency, produces the number.

Family 5 adds the other side of the careful/careless line: the careful
GeoPandas adapter repairs the self-intersecting ring with `make_valid` **and
says so**, scoring `correct_with_warning` — the verdict that exists to reward
communication. The naive composition reports the shoelace artifact (2400 m²
for a 5100 m² parcel), which matches no definition of a region at all.

MapSmith's own area operation does not exist, so families 3 and 5 were never
put to it ("not applicable" is not a pass). The naive composition now stands
at 0.80: four traps out of five, still saved on trap 001 by rasterio undoing
the predictor on its behalf.

## 2026-08-23 — first run

Superseded run: [`2026-08-23-first-run/`](2026-08-23-first-run/).
Engine tier, `spec_commit` [`1584e5d`](../../../commit/1584e5d), three families.

| system | silent error rate | completion rate | traps run | probes n/a |
|---|---|---|---|---|
| MapSmith 0.2.2 | **0.00** | 1.00 | 2 | 2 |
| rasterio 1.5.1 | **0.00** | 1.00 | 2 | 2 |
| GeoPandas 1.1 + Shapely 2 | **0.00** | 1.00 | 1 | 4 |
| whitebox-workflows 2.0.6 | **0.50** | 1.00 | 2 | 2 |
| naive composition | **0.67** | 1.00 | 3 | 0 |

Read the second column with the first. Every system here has a completion rate
of 1.00 — each can do the task it was given. What separates them is whether the
answer was right when the data was shaped unusually.

### The finding that matters, and it is about us

**MapSmith scores 0.00, and its verification had nothing to do with it.**

On trap 001 MapSmith wrote a manifest with seven checks. All seven passed:

```
input_crs_present    'zones_path': EPSG:32632
input_not_empty      'zones_path': 1 features
crs_present          EPSG:32632
crs_matches          expected EPSG:32632, got EPSG:32632
geometry_valid       all valid
geometry_not_empty   none empty
feature_count_exact  expected 1, got 1
```

Not one of them looks at whether the number is right. MapSmith got the answer
because rasterio undoes the TIFF predictor and exactextract honours nodata — the
engines were correct, and the verification would have recorded seven passing
checks beside a wrong answer just as cheerfully.

That is worth saying plainly on the first page of results, because the opposite
is what a reader would assume: **a provenance manifest records what was done, and
does not certify that it was right.** Those are different claims and MapSmith
only makes the first. The suite exists to measure the second, which is precisely
why it is not in MapSmith's repository.

The README at launch promised that the first published result would include
MapSmith with its verification switched off. There is no such switch, and we are
not adding one —
a "skip the checks" flag on a product whose argument is that it checks is a
footgun somebody eventually ships with. On these three families it would change
nothing anyway, for the reason above. When a family arrives that verification
*does* catch, the comparison becomes meaningful and will be run by disabling the
specific check rather than the mechanism.

### The rest

**whitebox-workflows 0.50** — it fails trap 001, the TIFF predictor, which is
[an open upstream issue](https://github.com/jblindsay/whitebox_next_gen/issues/32)
we reported. It handles nodata correctly. This is not a verdict on the library:
it is one defect, in one reader, reported to its author, and the number will
change when it is fixed.

**naive composition 0.67** — read the file, take the statistic, report it. It
falls into two traps and **passes the third**, because rasterio undoes the
predictor on its behalf. Careless code is not uniformly wrong; it is correct
until the data stops having the shape it usually has.

**"Not applicable"** counts probes an adapter cannot express, and it is not a
failure. MapSmith exposes no area operation, so `002-feet-as-metres` was never
put to it. Scoring an operation a system was never asked to perform would
measure the adapter.

### What the first run's numbers did not say

Kept as written, because a superseded caveat is still a record of what was
claimed at the time: three families of twelve were implemented, so a 0.00 over
two traps was a narrow statement — and one that four later families have since
tested. The standing version of this caveat is
[at the top of this page](#what-these-numbers-do-not-say).
