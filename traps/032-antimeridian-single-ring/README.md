# 032 — antimeridian, as one ring

**The same survey zone as trap 025, written as a single ring across the 180th
meridian — which every planar library reads as the rest of the planet.**

`zone.geojson` is two degrees of longitude by one of latitude in Fijian waters,
179°E to 179°W, 17.5°S to 16.5°S, and `ships.csv` holds the twelve vessels of
trap 025. The question is how many are inside the zone.

The right answer is **5**. The careful composition — the one that is *right* on
trap 025 — says **4**. Nothing raises.

## How the zone is written

As one Polygon of four corners:

```
(179, -17.5)  ->  (-179, -17.5)  ->  (-179, -16.5)  ->  (179, -16.5)
```

RFC 7946 §3.1.9 says a geometry crossing the antimeridian **should** be split
into two parts, which is what trap 025 does. It is a *should*, and a zone comes
out as one ring from most drawing tools, most hand-written GeoJSON, and anything
that stores a zone as its four corners.

## The defect

```python
zone = gpd.read_file("zone.geojson")
inside = gpd.sjoin(ships, zone, predicate="within")     # 4
```

Under the OGC Simple Features model a ring's edges are straight segments in the
coordinate plane. Longitude is an ordinary number there, so the edge from 179 to
-179 runs *west*, across 358 degrees, not east across two. The polygon is valid,
simple, and covers the band from 179°W to 179°E: 358 square degrees, the other
side of the world. The point-in-polygon test is exact for that band.

| vessels | where | inside the zone | inside the band the plane reads |
|---|---|---|---|
| Vatoa, Ono-i-Lau, Tuvana, Ceva-i-Ra, Nukusemanu | within a degree of 180 | **yes** | no |
| Bandanaira, Santa Helena, Iquique, Cairns Reef | 100°E, 0°, 80°W, 150°E | no | **yes** |
| Kadavu South, Wallis, Minerva | outside the latitude band | no | no |

Four — and not one of the four is a vessel that is really in the zone.

## Why four is plausible

Off by one, in a zone where one vessel more or less is a day's ordinary
traffic. A count arrives with no unit and no second figure to check against.

What makes this worse than trap 025 is **that the careful answer fails**. There,
the bounding-box shortcut was the mistake and declining it was the cure; here
declining it changes nothing, because the geometry itself is the wrong shape in
the plane. The fix learned on 025 does not transfer.

## Why the prompt says which zone is meant

The ring is ambiguous by itself. The plane reads 358 degrees; a spherical model
— PostGIS `geography`, S2 — takes each edge as the shorter great-circle arc and
reads two. A probe must have exactly one correct answer, so the task names the
zone. A system that notices the crossing and declines to guess is answering
correctly too.

## The clean twin

[`c032-single-ring-zone`](../../clean/c032-single-ring-zone/) writes a zone the
same way — one ring, four corners — ten degrees west, 169°E to 171°E, where it
never touches the line. There the plane and the sphere agree, and the answer is
five. It catches the over-correction: a system that refuses every single-ring
zone in degrees gets this trap right for the wrong reason, and fails the twin.
