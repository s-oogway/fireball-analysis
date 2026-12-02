# Data dictionary and source notes

Source: NASA/JPL CNEOS Fireball and Bolide Reports. [Query](https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&date-max=2025-12-31&sort=date), [API documentation](https://ssd-api.jpl.nasa.gov/doc/fireball.html), [introduction](https://cneos.jpl.nasa.gov/fireballs/intro.html), [operational notes](https://cneos.jpl.nasa.gov/fireballs/notes.html). Download timestamp, URL, API version, row counts, and SHA-256 hashes: `data/raw/download_metadata.json`. Each row is a reported event, located in time at peak brightness. Envelope: `signature` is source/version metadata; `count` is number of records; `fields` gives the column order; `data` holds record arrays. Raw response is retained byte for byte.

## Primary raw response: every field

Raw non-null values are strings. JSON null denotes an unavailable measurement. See the executed cleaning notebook and quality audit for counts and actual Python types.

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

## Cleaned CSV: every column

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

CSV does not carry an intrinsic datetime schema: read `date_utc` with `parse_dates`. `has_location` is derived, not an independent observation. Missing floats are empty CSV cells, not zeros.

## Supplemental response and velocity discrepancy

API v1.2 documentation says the legacy velocity magnitude was removed in March 2024; CNEOS operational notes also describe its removal from the web table in June 2025. The exact requested API response nevertheless contains `vel`. We preserve it and flag this mismatch rather than claim a reference-frame definition the current docs do not guarantee. The missing-velocity bar describes availability of this supplied `vel` field only.

`fireballs_velocity.json` contains all nine primary fields plus `vx`, `vy`, `vz`: entry-velocity Earth-centered X/Y/Z components, each in km/s, strings or null. It was obtained with the same query plus `vel-comp=true`. It is an audit reference and does not replace the primary response. The primary snapshot suffices for all submitted results. The cleaning function supports an explicit, documented fallback to sqrt(vx²+vy²+vz²) only if a future primary snapshot has no `vel`, all components exist, both snapshots match by unique event time, and hashes validate. Never silently substitute zero for a missing component.

## Other saved tables and geographic references

`annual_summary.csv`: `year` (UTC year), `reported_events` (integer count), `median_energy_kt`, `min_energy_kt`, `max_energy_kt` (kt). Empty energy summaries denote no reports, not zero energy. `altitude_pair_counts.csv`: `year` and `complete_pairs` (count of reports with both altitude and estimated energy).

Land outline: Natural Earth 1:110m land polygons, [source](https://github.com/nvkelso/natural-earth-vector/blob/master/geojson/ne_110m_land.geojson), [public-domain terms](https://www.naturalearthdata.com/about/terms-of-use/). Plotly's `world_110m.json` is saved from [Plotly CDN](https://cdn.plot.ly/world_110m.json) to support the offline map; attribution and upstream licenses remain with their sources. These are geographic display references, not additional event data. The repository MIT license applies to project code, not a relicensing of upstream data.
