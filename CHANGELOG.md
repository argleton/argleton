# Changelog

All notable changes to Argleton are documented here, in the format of
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/). This project follows
[semantic versioning](https://semver.org/).

This file starts at 0.5.0. Releases before it are described by their tags and
by the dated sections of [`results/README.md`](results/README.md), which is
where this project's findings have always been written — the omission was that
a reader had nowhere to see, in one place, what changed between two versions of
the suite itself.

## [Unreleased]

## [0.10.0] - 2026-12-08

### Added

- **Family 33, `directional-slope`: trap 036 and its clean twin c036.** A
  45-degree route across a 2 percent plane has a longitudinal slope of 1.41
  percent, but a measurement of the terrain's slope under it reports 2.00
  percent — the same unit, an ordinary number, and nothing warns. The clean
  twin is the route parallel to the maximum gradient, where using the DEM's
  own slope is right, so a system cannot score well by refusing. MapSmith's
  longitudinal grade answers 1.41; whitebox-workflows, naive composition and
  QGIS answer with the terrain's slope and fail silently. GeoPandas has no
  such operation and is `unsupported`.

### Fixed

- The directional-slope fixture builders honour the destination passed by the
  runner, so each system receives its inputs in the per-probe work directory.
- The directional-slope adapters no longer calculate a gradient themselves:
  GeoPandas is `unsupported`, while Whitebox uses its native slope and mean.
  An earlier run draft was regenerated after the correction.
- The MapSmith adapter redacts local temporary paths from every refusal and
  error detail, keeping the input filename without publishing the machine's
  directory layout. A regression test executes the real trap 035 refusal.


## [0.9.0] - 2026-12-03

### Added

- **Family 32, `interpolation-field-fallback`: trap 035 and its clean twin
  c035.** Four rain gauges at the corners of a 100 m square, one reading each,
  saved as text — the everyday residue of a CSV import. Measured on
  whitebox-workflows 2.0.6, a field the tool cannot read as a number is
  replaced by the feature's position in the file (the signature's default is
  the literal `field_name="FID"`; the same substitution covers a name that is
  not in the layer and a null in a row). The centre of the square reads 1.5 —
  the mean of the FIDs — where the truth is 2.175, and both are ordinary
  readings for the same light-rain morning. The whitebox-tools command-line
  engine refuses the same input: the fallback lives in the Python library,
  not the algorithm. Reported upstream as
  [whitebox_next_gen#63](https://github.com/jblindsay/whitebox_next_gen/issues/63).
- **Run 2026-12-02-trap-035**: all thirty-two families, 35 traps and 35 clean
  probes, nine systems. MapSmith 0.0000 silent errors at 1.00 completion;
  whitebox 0.80 silent-error rate at 1.00 completion; gis-mcp 0.2273. The published
  table now includes family 32.

### Fixed

- The MapSmith adapter redacts local temporary paths from refusal details
  before they are written into result files; a run artefact had carried an
  absolute path from the machine that produced it. Older artefacts were
  corrected in place and in the repository history.

## [0.8.0] - 2026-12-01

One probe pair and the run that covers it. Since 0.7.0 the suite gained its
thirty-first family, and the careful composition lost its 0.00 to it. 0.8.0
carries the 34 traps and 31 families of the current run,
`2026-12-01-trap-032`, and the adapters it was made with. A minor version,
because a new probe pair changes the rates a rerun gives.

### Added

- **Family 31, `antimeridian-ring`: trap 032 and its clean twin c032.** A
  survey zone of two degrees by one in Fijian waters, 179°E to 179°W, written
  as a single ring across the 180th meridian — RFC 7946 §3.1.9's split is a
  *should*, not a *must*. In the plane the edge from 179° to −179° runs west
  across 358 degrees, so the polygon covers the band round the planet: the
  vessel count comes back as 4 where the truth is 5, and not one of the four
  is a vessel that is really in the zone. First measured in run
  `2026-12-01-trap-032`, which is the run the table now shows.

### Changed

- **The careful composition's 0.00 ends, and the table says why.** Declining
  the bounding-box shortcut was the cure on trap 025; on a single ring across
  the 180th meridian it changes nothing, so the GeoPandas row moves from 0.00
  to 0.0588 — one wrong answer in 17 traps, on 032 alone. rasterio's stays at
  zero. The CI gate that pinned both careful adapters to zero now pins this:
  rasterio at zero, geopandas slipping on 032 and nowhere else.
- **The naive baseline pin moves to 0.8824** — the pin doing its job rather
  than a number being adjusted: the denominator grew when the suite reached
  thirty-four traps, and the four passes are unchanged.
- **The current run measures MapSmith 0.13.1.** Between 0.7.0 and this
  release two runs moved the first row's label through 0.12.2, 0.13.0 and
  0.13.1 with every verdict unchanged, probe by probe; the section of the run
  on 0.13.0 in `results/README.md` says what the row does not cover — that
  release corrects a silent error in MapSmith's interpolation, and no family
  here interpolates.

## [0.7.0] - 2026-11-26

The release that catches the package up with the page. Since 0.6.0 the suite
gained two probe pairs and a family, the QGIS adapters were corrected, and six
runs were published from a checkout the wheel on PyPI did not carry: a reader
who installed 0.6.0 could not reproduce the table. 0.7.0 carries the 33 traps
and 30 families of the current run, `2026-11-26-mapsmith-v0-12-2`, and the
adapters it was made with. A minor version, because two probes and a corrected
adapter change the rates a rerun gives.

### Added

- **Family 30, `declared-datum-shift`: trap 033 and its clean twin c033.** A
  station on Monte Mario whose CRS declares the full seven-parameter
  transformation to WGS 84. PROJ reports accuracy -1 for a Helmert built from
  `+towgs84` exactly as it does for a ballpark, so the number alone cannot say
  whether a datum shift ran: a system that reads -1 as "ballpark" returns the
  source latitude, 45.5 where the truth is 45.500669074, or refuses an
  operation the CRS itself declares. The twin carries a zero shift, where
  leaving the coordinates alone is the right answer. First measured in run
  `2026-10-29-declared-datum-shift`.
- **The first probe with more than one step: trap 034 and c034**, in the
  `implicit-parameter-units` family beside trap 007. Select one well, buffer it
  by 500 metres, return the IDs of the other wells inside the buffer, in order.
  The intermediate polygon is never part of the answer, so a buffer of 500
  degrees leaves no trace but the list: 24 IDs where the truth is 3. The truth
  is an ordered array with tolerance 0. First measured in run
  `2026-10-30-multi-step-selection`, which is the run the table now shows.
- **`METHOD.md` says when an adapter may be extended, and when it may not.**
  Git history fixes the adapter code a result names, not whether an adapter was
  widened after its verdicts were read. Adapters are extended in one pass before
  the verdicts, frozen for that run, and changed afterwards only to fix a defect
  against the rule they state, with an erratum. The rule binds every adapter,
  the product's own included.
- **Contributor instructions for AI agents**, in `AGENTS.md`.

### Changed

- **The MapSmith row names the release and the commit it ran.** It used to say
  "MapSmith (main)", which went out of date on its own the day a release changed
  what an operation writes. Runs `2026-10-09`, `2026-10-25`, `2026-10-26` and
  `2026-10-29` name 0.9.0, 0.10.0, 0.10.1 and 0.11.0; across the first three,
  every verdict on every probe is unchanged.
- **nkarasiak/qgis-mcp is measured at 0.15.1 and then at 0.15.3.** From 0.15.1
  it passes on QGIS's reason for refusing a Voronoi diagram: c022 is answered
  and its completion rate is 1.00.
- **The current run measures MapSmith 0.12.2**, `2026-11-26-mapsmith-v0-12-2`.
  The table had named 0.11.0 through three MapSmith releases; all 594 verdicts
  match the run before it, probe by probe.
- **The suite is 33 traps over 30 families** (31 over 29 in 0.6.0), and the
  naive rate pinned in CI follows the larger denominator.
- **`CITATION.cff` and `.zenodo.json` credit the author beside the project**,
  with ORCID.
- **Trap 021's README says what MapSmith has answered since its observed table
  was written**, as a dated note: the table records what each system answered
  when the trap was added, and one row has moved twice since.

### Fixed

- **An `unsupported` verdict keeps the adapter's reason.** "Does not implement"
  covers two findings -- the system has no such operation, or this installation
  of it is not licensed for one -- and only the adapter knows which. The runner
  wrote the same generic sentence for both and dropped the adapter's warnings,
  so a result file could not tell them apart even when the adapter did. The
  detail now carries them; scores are unchanged.

- **The three QGIS rows count one silent error fewer, and it was ours.** Trap
  028 asks for a ground area in square metres; the QGIS adapters asked
  `area($geometry)`, planar in square degrees, although their own rule is to
  pass the ellipsoid for a ground area and they did for trap 008. With the
  ellipsoid the engine answers inside the tolerance: 0.3226 (10 of 31) where
  0.3548 was published. Erratum and run `2026-09-27-qgis-ground-area` in
  `results/`. Trap 010 was examined for the same reason and stands, with the
  reason in the adapter. The QGIS engine adapter also keeps the warnings
  `qgis_process` writes to its JSON log and stderr on a successful run.

- **The links on the PyPI page resolve.** PyPI renders the README with nothing
  to resolve a relative link against, so the erratum, `FAMILIES.md` and every
  link into `results/` answered 404 there. The build now rewrites them to GitHub
  URLs pinned to the release tag; on GitHub the README is unchanged.

## [0.6.0] - 2026-09-26

A correction release. Trap 024's truth was wrong from 2026-08-30, in favour of
the systems that corrected a half cell twice and against the ones that were
right; this release carries the corrected truth, the erratum, and the first run
scored against it (`2026-09-26-trap-024-corrected`). A result computed with
0.5.0 on trap 024 is not comparable with one computed now, which is why this is
a minor version and not a patch.

### Fixed

- **Trap 024's truth was wrong, from 2026-08-30.** It said the lowest cell of
  `hollow.tif` is at 412090; the file says 412105. The premise was a sentence
  that GDAL "leaves the geotransform alone" for a PixelIsPoint file, which GDAL
  documents the other way (RFC 33): it moves the stored tie point half a cell on
  write and on read. Systems that answered correctly -- the naive composition,
  and the three QGIS rows -- were scored `silent_error`; MapSmith and the rasterio
  adapter, which corrected the half cell a second time, were scored `correct`.
  The fixture is unchanged. The truth, the README, the clean twin's derivation
  and `FAMILIES.md` are corrected; the rasterio adapter no longer corrects
  twice; the published runs are left as they were, with an erratum in
  `results/README.md` recounting them. The trap's accepted refusals are
  narrowed with it: the file has one answer, so a refusal counts only when it
  names what goes wrong (a raw tie point read as a corner, or a correction made
  twice), not when it says "pixel is point". argleton.org rescores the published
  run against the truths in the tree with the runner's own comparison, traps
  only, and says nothing once a run agrees with them.

## [0.5.0] - 2026-09-21

Thirty-one commits since 0.4.0. The headline is that a third-party system was
measured against the engine it wraps, for the first time, and the result is
that the wrapper is not the thing to blame.

### Added

- **Three QGIS rows, and they are the same QGIS.** The processing engine driven
  headless through `qgis_process`, and the two MCP servers that run inside a
  live QGIS and forward to it — `nkarasiak/qgis-mcp` 0.14.0 over its plugin
  socket, QGIS Agent MCP 0.5.0 over its local bridge. All three answer **every
  one of the thirty-one traps**, nothing unsupported, and all three come out at
  the same silent-error rate of **0.3871**.

  That equality is the finding, and it is only readable because the engine has
  a row of its own: the wrappers inherit it, neither adding a correct answer
  nor losing one. Without the engine's row, three equal numbers read as three
  equally defective servers, and that reading would be wrong. The engine's row
  was built first for exactly this reason.

  The chains are shared by all three adapters in one file, so a difference
  between the rows can only come from the system rather than from a chain that
  drifted between copies.

- **`gis-mcp` 0.15.0**, the first system here whose defects are not ours to
  fix, published on 2026-09-10 after its maintainer was told first.

- **Family 29, `ring-role-by-winding`.** A shapefile carries no nesting, so
  which ring is a hole is decided by the direction it is wound and by nothing
  else. An inner ring wound like its parent reads as a second shell and its
  area is added: 31000 m² where the truth is 29000, +6.9% in the owner's
  favour, with the right bounding box, the right CRS and no warning.

### Changed

- **`argleton.__version__` is derived instead of written.** It answered
  `0.1.0.dev0` while 0.4.0 was on PyPI, across four releases, because the
  number lived in two places and only one was on a checklist. Nothing inside
  the package read it, so nothing caught it. It now comes from the installed
  distribution, or from `pyproject.toml` when running from a checkout, and a
  test compares the two.

- **The naive baseline pin moves to 0.9355**, which is the pin doing its job
  rather than a number being adjusted: the denominator grew when the suite
  reached thirty-one traps.

- **A fixture build that dies with no output is retried on its signature, not
  on a count.** One retry had been calibrated against 370 builds, where a
  doubled failure is about one in a thousand. At nine adapters and 558 builds
  the same doubled failure is about one in twenty. The constant was not wrong
  when it was written; it went wrong when the table grew, and nothing was
  watching it. The retry now keys on what the death looks like — both output
  streams empty, because the process never ran — which is stricter than what it
  replaces: a builder that fails while saying something now fails on the first
  attempt.

### Fixed

- **The site sorted both QGIS MCP servers below the naive baseline**, the row
  that exists to be the worst line on the page, because neither matched a
  prefix in the ordering list and an unmatched row sorts last. The comment
  above that list had named their correct place two months earlier — beside
  `gis-mcp`, with the engine they call directly underneath. A rule stated in a
  comment and not executed by code is not a rule; a test covers it now.

- **The site said "every system here completes every clean probe"** directly
  under a column showing two systems that do not.

- **Three surfaces said every number comes from calling code in the same
  process rather than over a transport.** Two rows are a TCP socket and a local
  bridge into a live QGIS, which is what their own labels say.

- **The results page said we had "found nothing of its own" about one wrapper**,
  seven lines after describing a property of that wrapper. The true sentence is
  "nothing that makes an answer wrong", and the notification rule is restated
  around it.

- **"In opposite directions" described two rows with the same probe, the same
  verdict and the same completion rate.** They differ in how they fail.

- **`FAMILIES.md` published four false sentences about its own count** while
  two guards on counts were green, because they watched three other sentence
  shapes. The numbers are derived now, and an unexplained spelled-out number in
  that file is a failure rather than a gap.

- **The results index counts its own rows** instead of only checking the ones
  that happen to be listed, and the tool count is asked of the server rather
  than written down.

- **`publish_run.py`** — in the private workspace, but its effects are here —
  refuses to publish an adapter whose failures all carry one message: that is a
  system we could not reach, not a system that got things wrong. A run was
  minutes from publishing `completion 0.2258` for a third-party server whose
  62 probes had all failed to connect.
