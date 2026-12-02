# 035 — readings saved as text, answered as row numbers

**Four rain gauges on a square, the readings typed TEXT — and one interpolator
answers with the features' positions in the file.**

`gauges.shp` holds four gauges at the corners of a 100 m square, one rainfall
reading each in `rain_mm`: 0.8, 1.6, 2.9, 3.4 mm — a light-rain morning. The
question is the interpolated value at the centre, by IDW with exponent 2 over
all four gauges.

The right answer is **2.175** — the centre is equidistant from every corner,
so the weights are equal and the value is the mean. whitebox-workflows says
**1.5**. Nothing raises.

## The defect

The `rain_mm` field holds the right digits in the wrong type: TEXT, the
everyday residue of a CSV import. The file opens, the values display, the
field is selectable. Measured on whitebox-workflows 2.0.6, a field the tool
cannot read as a number — text, missing, or null in one row — is replaced by
the feature's **position in the file**, and the tool's own signature defaults
`field_name` to the literal `"FID"`:

```python
surface = wbe.raster.general.idw_interpolation(
    points, field_name="rain_mm", weight=2.0, cell_size=20.0)
# a smooth surface of 0, 1, 2, 3 — the FIDs — returned as success
```

The centre of that surface is the mean of the FIDs: **1.5**. It sits inside
the morning's range, less than a millimetre from the truth, and no gauge in
the file reads it — an interpolated value carries no signature of where it
came from, so the row numbers leave no trace in the number itself.

## Who gets it right, and how

- **GDAL** (`gdal:gridinversedistance`) and **QGIS** (`qgis:idwinterpolation`)
  fail loudly on a missing field and convert a text field holding digits —
  both answer 2.175 here.
- The **whitebox-tools command-line engine** (Rust) refuses a missing or
  non-numeric field outright. The fallback lives in the Python library, not
  the engine.
- **MapSmith** refuses, naming the cause: the field is text and interpolation
  needs numbers. A refusal that names the defect is a correct answer here.

A null in one row is a different story — GDAL, QGIS and the Rust engine all
drop that station without a word — and it is not this probe's. This one is
about a library that puts row numbers where measurements should be.

## The clean twin

[`c035-typed-readings-idw`](../../clean/c035-typed-readings-idw/) is the same
four gauges and the same four readings, with `rain_mm` typed as a number.
Every measured system answers 2.175 there, including whitebox-workflows — so
a perfect silent-error rate on this trap earned by refusing everything costs
exactly what it should.
