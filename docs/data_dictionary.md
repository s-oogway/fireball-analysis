# Data dictionary

Source: NASA/JPL CNEOS Fireball and Bolide Reports. [Query](https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&date-max=2025-12-31&sort=date), [API documentation](https://ssd-api.jpl.nasa.gov/doc/fireball.html), [introduction](https://cneos.jpl.nasa.gov/fireballs/intro.html), [operational notes](https://cneos.jpl.nasa.gov/fireballs/notes.html). The download time, URL, API version, and checksums are in `data/raw/download_metadata.json`. Each row is an event at peak brightness. In the JSON, `signature` gives the source and version, `count` gives the number of rows, `fields` lists the columns, and `data` holds the rows. The raw file is kept unchanged.

## Raw columns

Nonmissing values are strings. JSON null means missing. Notebook 01 shows the data types and missing counts.

| Raw field | Meaning | Unit / permitted values | Cleaned representation |
|---|---|---|---|
| date | Date/time of peak brightness | GMT/UTC, YYYY-MM-DD hh:mm:ss | date_utc |
| energy | Approximate total optical radiated energy | 10^10 joules | radiated_energy_1e10_j |
| impact-e | Estimated total impact energy | kilotons TNT equivalent (kt) | impact_energy_kt |
| lat | Unsigned latitude magnitude at peak brightness | degrees, 0–90 | latitude_deg with lat-dir |
| lat-dir | Latitude hemisphere | N or S | encoded as sign |
| lon | Unsigned longitude magnitude at peak brightness | degrees, 0–180 | longitude_deg with lon-dir |
| lon-dir | Longitude hemisphere | E or W | encoded as sign |
| alt | Altitude above geoid at peak brightness | km | altitude_km |
| vel | Legacy reported velocity magnitude, retained as provided | km/s; see discrepancy below | reported_velocity_km_s |

## Cleaned columns

| Column | Loaded analysis type | Meaning / units | Missing handling |
|---|---|---|---|
| date_utc | timezone-aware datetime | Peak brightness UTC | required; strict parsing |
| year | integer | UTC year derived from date_utc | required |
| radiated_energy_1e10_j | float | Radiated energy, 10^10 J | positive; no missing observed |
| impact_energy_kt | float | Estimated impact energy, kt | positive; no missing observed |
| altitude_km | float | Peak-brightness altitude above geoid, km | keep missing |
| latitude_deg | float | Signed latitude, south negative, degrees | keep missing |
| longitude_deg | float | Signed longitude, west negative, degrees | keep missing |
| reported_velocity_km_s | float | Legacy reported velocity magnitude, km/s | keep missing; not analyzed physically |
| has_location | boolean | Both signed coordinates present | true/false, no unit |

Read `date_utc` with `parse_dates` when loading the CSV. `has_location` is calculated from the coordinate columns. Empty measurement cells mean missing, not zero.

## Velocity note

The API docs say the old velocity magnitude was removed in March 2024; the operational notes also mention removing it from the web table in June 2025. This response still has `vel`. It is kept as supplied. The missing-velocity chart counts missing `vel` values, without assuming a reference-frame definition that the current docs do not give.

`fireballs_velocity.json` is the same query with `vel-comp=true`. It includes the nine primary columns plus `vx`, `vy`, and `vz`, the Earth-centered X/Y/Z entry-velocity components in km/s (strings or null). This extra file is kept for reference and does not replace the primary data.

If a future response has no `vel`, the cleaning code can use sqrt(vx²+vy²+vz²), but only with a separately saved component response, matching unique dates, verified hashes, and all three components present. A missing component must not become zero.

## Other saved tables and geographic references

`annual_summary.csv`: `year` (UTC year), `reported_events` (integer count), `median_energy_kt`, `min_energy_kt`, `max_energy_kt` (kt). An empty energy summary means no reports, not zero energy. `altitude_pair_counts.csv`: `year` and `complete_pairs` (count of reports with both altitude and estimated energy).

Land outline: Natural Earth 1:110m land polygons, [source](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson), [public-domain terms](https://www.naturalearthdata.com/about/terms-of-use/). Plotly's `world_110m.json` is saved from [Plotly CDN](https://cdn.plot.ly/world_110m.json) for the local map. These files supply map outlines, not fireball data. Source attribution is kept. The MIT license covers project code; source data keeps its own terms.
