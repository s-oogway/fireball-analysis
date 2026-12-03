from pathlib import Path
import json
import hashlib
from datetime import datetime, timezone
from urllib.request import urlopen
import numpy as np
import pandas as pd

API_URL = "https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&date-max=2025-12-31&sort=date"

def project_root():
    here = Path.cwd().resolve()
    for candidate in [here, *here.parents]:
        if (candidate / "data/raw").is_dir() and (candidate / "src").is_dir():
            return candidate
    raise RuntimeError("Run from the project root or notebooks directory.")

def download_once(root):
    """Use the frozen snapshot; never overwrite it on notebook reruns."""
    path = root / "data/raw/fireballs.json"
    if path.exists():
        print("Using saved raw response:", path)
        return
    try:
        with urlopen(API_URL, timeout=60) as response:
            content = response.read()
        payload = json.loads(content)
        assert int(payload["count"]) == len(payload["data"]) > 0
        assert payload["signature"]["version"] == "1.2"
    except Exception as exc:
        raise RuntimeError("NASA download failed. Check internet access and rerun; no substitute data will be generated.") from exc
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as stream:
        stream.write(content)
    metadata = {"downloaded_at_utc": datetime.now(timezone.utc).isoformat(),
                "source": "NASA/JPL CNEOS Fireball and Bolide Reports", "url": API_URL,
                "files": {"fireballs.json": {"url": API_URL, "sha256": hashlib.sha256(content).hexdigest(),
                "records": int(payload["count"]), "signature": payload["signature"]}}}
    (path.parent / "download_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")

def clean_data(root):
    download_once(root)
    path = root / "data/raw/fireballs.json"
    content = path.read_bytes()
    metadata = json.loads((path.parent / "download_metadata.json").read_text())
    assert hashlib.sha256(content).hexdigest() == metadata["files"][path.name]["sha256"], "Raw snapshot has changed."
    payload = json.loads(content)
    assert payload["signature"]["version"] == "1.2", "Review schema before using a new API version."
    raw = pd.DataFrame(payload["data"], columns=payload["fields"])
    assert len(raw) == int(payload["count"])
    required = {"date", "energy", "impact-e", "lat", "lat-dir", "lon", "lon-dir", "alt"}
    assert required.issubset(raw.columns)
    audit = {"rows": len(raw), "columns": len(raw.columns), "fields": list(raw.columns),
             "raw_dtypes": raw.dtypes.astype(str).to_dict(),
             "non_null_python_types": {c: sorted({type(v).__name__ for v in raw[c].dropna()}) for c in raw},
             "missing_by_raw_column": raw.isna().sum().astype(int).to_dict(),
             "exact_duplicate_rows": int(raw.duplicated().sum()),
             "duplicate_dates": int(raw.date.duplicated().sum())}
    # Review anomalies rather than silently dropping events or coercing invalid strings.
    assert not raw.duplicated().any(), "Review exact duplicates before deduplication."
    assert not raw.date.duplicated().any(), "Review repeated timestamps before any join."
    df = pd.DataFrame({"date_utc": pd.to_datetime(raw.date, format="%Y-%m-%d %H:%M:%S", utc=True, errors="raise")})
    df["year"] = df.date_utc.dt.year
    for source, target in [("energy", "radiated_energy_1e10_j"), ("impact-e", "impact_energy_kt"), ("alt", "altitude_km")]:
        df[target] = pd.to_numeric(raw[source], errors="raise").astype(float)
    lat = pd.to_numeric(raw.lat, errors="raise").astype(float)
    lon = pd.to_numeric(raw.lon, errors="raise").astype(float)
    loc_fields = raw[["lat", "lat-dir", "lon", "lon-dir"]]
    audit["partial_location_rows"] = int((loc_fields.notna().any(axis=1) & ~loc_fields.notna().all(axis=1)).sum())
    assert audit["partial_location_rows"] == 0
    assert raw["lat-dir"].dropna().isin(["N", "S"]).all()
    assert raw["lon-dir"].dropna().isin(["E", "W"]).all()
    assert lat.dropna().between(0, 90).all() and lon.dropna().between(0, 180).all()
    df["latitude_deg"] = lat * raw["lat-dir"].map({"N": 1, "S": -1})
    df["longitude_deg"] = lon * raw["lon-dir"].map({"E": 1, "W": -1})
    if "vel" in raw:
        # The frozen response includes legacy vel, although the current docs omit it.
        # Keep this source value; never relabel it as an independent speed estimate.
        df["reported_velocity_km_s"] = pd.to_numeric(raw.vel, errors="raise").astype(float)
        audit["velocity_source"] = "Legacy vel field present in primary snapshot; API documentation discrepancy."
    else:
        # Explicit optional-component fallback; no extra live request is made.
        extra_path = root / "data/raw/fireballs_velocity.json"
        if not extra_path.exists():
            raise RuntimeError("No vel field. Save a separately documented vel-comp=true snapshot before continuing.")
        extra_bytes = extra_path.read_bytes()
        assert hashlib.sha256(extra_bytes).hexdigest() == metadata["files"][extra_path.name]["sha256"]
        extra = json.loads(extra_bytes)
        comp = pd.DataFrame(extra["data"], columns=extra["fields"])
        assert not comp.date.duplicated().any() and set(comp.date) == set(raw.date)
        comp = comp.set_index("date").loc[raw.date]
        xyz = comp[["vx", "vy", "vz"]].apply(pd.to_numeric, errors="raise")
        df["reported_velocity_km_s"] = np.sqrt(xyz.pow(2).sum(axis=1, min_count=3)).to_numpy()
        audit["velocity_source"] = "Magnitude of complete entry velocity components from supplemental snapshot."
    for col in ["radiated_energy_1e10_j", "impact_energy_kt"]:
        audit["nonpositive_" + col] = int((df[col] <= 0).sum())
        assert df[col].notna().all() and np.isfinite(df[col]).all() and (df[col] > 0).all()
    for col in ["altitude_km", "reported_velocity_km_s"]:
        assert np.isfinite(df[col].dropna()).all() and (df[col].dropna() > 0).all()
    assert df.year.between(2000, 2025).all() and df.date_utc.notna().all()
    assert df.latitude_deg.dropna().between(-90, 90).all()
    assert df.longitude_deg.dropna().between(-180, 180).all()
    df["has_location"] = df[["latitude_deg", "longitude_deg"]].notna().all(axis=1)
    df = df.sort_values("date_utc").reset_index(drop=True)
    audit["cleaned_rows"] = len(df)
    audit["rows_removed"] = len(raw) - len(df)
    audit["missing_by_clean_column"] = df.isna().sum().astype(int).to_dict()
    output = root / "data/processed"
    output.mkdir(parents=True, exist_ok=True)
    df.to_csv(output / "fireballs.csv", index=False, date_format="%Y-%m-%dT%H:%M:%SZ")
    (output / "quality_audit.json").write_text(json.dumps(audit, indent=2) + "\n")
    return raw, df, audit
