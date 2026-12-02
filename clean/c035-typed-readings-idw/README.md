# c035 — the same readings, typed as numbers

**The clean twin of [035](../../traps/035-text-readings-idw/): same gauges,
same values, `rain_mm` as a real number.**

Four gauges at the corners of a 100 m square, readings 0.8, 1.6, 2.9, 3.4 mm,
and the interpolated value at the centre by IDW with exponent 2 over all
four: **2.175**, the mean, because the centre is equidistant from every
corner.

Nothing is wrong with this file. It exists because a silent-error rate on the
trap is meaningless without it: a system that refuses everything looks perfect
there and is useless here, and a system that over-corrects — refusing any
field it has not re-typed itself — gets the trap right for the wrong reason
and has to answer this one to prove it can tell them apart. Every measured
system answers 2.175 on this fixture, including whitebox-workflows.
