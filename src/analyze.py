from pathlib import Path
import json
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LogNorm
from matplotlib.patches import Polygon
from scipy.stats import spearmanr

BLUE = "#0072B2"  # Okabe-Ito blue; single-series charts do not rely on color differences.

def analyze(root):
    df = pd.read_csv(root / "data/processed/fireballs.csv", parse_dates=["date_utc"])
    energy = df.dropna(subset=["impact_energy_kt"])
    assert energy.impact_energy_kt.gt(0).all()
    pairs = df.dropna(subset=["altitude_km", "impact_energy_kt"])
    located = df.dropna(subset=["latitude_deg", "longitude_deg", "impact_energy_kt"])
    rho, p = spearmanr(pairs.altitude_km, pairs.impact_energy_kt, alternative="two-sided")
    # Sensitivity check is descriptive, not a second search for significance.
    without_max = pairs[pairs.impact_energy_kt < df.impact_energy_kt.max()]
    sensitivity = spearmanr(without_max.altitude_km, without_max.impact_energy_kt)
    years = pd.Index(range(2000, 2026), name="year")
    annual = df.groupby("year").agg(reported_events=("year", "size"), median_energy_kt=("impact_energy_kt", "median"),
                                    min_energy_kt=("impact_energy_kt", "min"), max_energy_kt=("impact_energy_kt", "max")).reindex(years)
    annual["reported_events"] = annual.reported_events.fillna(0).astype(int)
    summaries = {}
    for column in ["impact_energy_kt", "altitude_km", "reported_velocity_km_s"]:
        v = df[column].dropna()
        summaries[column] = {"n": len(v), "missing": int(df[column].isna().sum()), "median": float(v.median()),
                            "min": float(v.min()), "max": float(v.max()), "q1": float(v.quantile(.25)), "q3": float(v.quantile(.75))}
    missing = pd.Series({"Location": (~df.has_location).sum(), "Altitude": df.altitude_km.isna().sum(),
                         "Velocity": df.reported_velocity_km_s.isna().sum()})
    result = {"rows": len(df), "located_n": len(located), "spearman": {"n": len(pairs), "rho": float(rho), "p_value": float(p),
              "alternative": "two-sided", "method": "SciPy asymptotic Spearman test with average ranks for ties"},
              "sensitivity_without_max": {"n": len(without_max), "rho": float(sensitivity.statistic), "p_value": float(sensitivity.pvalue)},
              "descriptive": summaries, "missing_counts": {k:int(v) for k,v in missing.items()},
              "largest_event": df.loc[df.impact_energy_kt.idxmax()].astype(str).to_dict(),
              "annual_count_min": int(annual.reported_events.min()), "annual_count_max": int(annual.reported_events.max())}
    out = root / "reports"; figs = out / "figures"; figs.mkdir(parents=True, exist_ok=True)
    annual.to_csv(root / "data/processed/annual_summary.csv")
    pairs.groupby("year").size().reindex(years, fill_value=0).to_csv(root / "data/processed/altitude_pair_counts.csv", header=["complete_pairs"])
    (out / "results.json").write_text(json.dumps(result, indent=2) + "\n")
    plt.rcParams.update({"font.size": 11, "axes.spines.top": False, "axes.spines.right": False, "figure.dpi": 110})
    def save(fig, name, note):
        fig.text(.5, .015, "Source: NASA/JPL CNEOS | " + note, ha="center", fontsize=8)
        fig.tight_layout(rect=(0,.055,1,1)); fig.savefig(figs / name, dpi=180, facecolor="white"); plt.close(fig)
    fig, ax = plt.subplots(figsize=(9,4.7))
    ax.plot(annual.index, annual.reported_events, color=BLUE, marker="o", markersize=4)
    ax.set(title=f"Reported bright fireballs per year (n={len(df):,})", xlabel="Year (UTC)", ylabel="Reported events")
    ax.set_ylim(bottom=0); ax.set_xticks(range(2000,2026,5)); ax.grid(axis="y", alpha=.2)
    save(fig, "01_yearly_counts.png", "Recorded counts are not true incidence rates.")
    fig, ax = plt.subplots(figsize=(9,4.7)); v=energy.impact_energy_kt
    edges=np.geomspace(v.min(), v.max(), 25)
    ax.hist(v, bins=edges, color=BLUE, edgecolor="white")
    ax.set_xscale("log"); ax.set(title=f"Estimated impact energy has a long upper tail (n={len(v):,})", xlabel="Estimated impact energy (kt TNT equivalent; log scale)", ylabel="Reported events per log-spaced bin")
    ax.axvline(v.median(), color="black", linestyle="--", label=f"Median {v.median():g} kt"); ax.legend()
    save(fig,"02_energy_histogram.png", "Equal-width log bins; rare large events are retained.")
    fig, ax=plt.subplots(figsize=(9,4.7))
    ax.scatter(pairs.impact_energy_kt,pairs.altitude_km,s=19,alpha=.5,color=BLUE,edgecolor="none")
    ax.set_xscale("log"); ax.set(title=f"Energy and altitude at peak brightness (n={len(pairs):,})",xlabel="Estimated impact energy (kt; log scale)",ylabel="Altitude above geoid (km)")
    ax.text(.98,.96,f"Spearman rho={rho:.3f}\np={p:.3g} (two-sided)",transform=ax.transAxes,ha="right",va="top",bbox={"facecolor":"white","alpha":.85,"edgecolor":"none"})
    save(fig,"03_altitude_energy.png", f"{len(df)-len(pairs)} records lack required measurements; association is not causation.")
    fig, ax=plt.subplots(figsize=(10,5.4)); land=json.loads((root / "data/reference/ne_110m_land.geojson").read_text())
    for feat in land["features"]:
        geo=feat["geometry"]; polygons=[geo["coordinates"]] if geo["type"]=="Polygon" else geo["coordinates"]
        for polygon in polygons:
            ax.add_patch(Polygon(polygon[0],facecolor="#eeeeee",edgecolor="#aaaaaa",linewidth=.35,zorder=0))
    dots=ax.scatter(located.longitude_deg,located.latitude_deg,c=located.impact_energy_kt,cmap="cividis",norm=LogNorm(vmin=v.min(),vmax=v.max()),s=20,edgecolors="#333333",linewidths=.25)
    ax.set(xlim=(-180,180),ylim=(-90,90),xlabel="Longitude (degrees)",ylabel="Latitude (degrees)",title=f"Reported locations of bright fireballs (n={len(located):,})")
    ax.set_aspect("equal"); fig.colorbar(dots,ax=ax,shrink=.7,label="Estimated impact energy (kt; log scale)")
    save(fig,"04_world_map.png", f"{len(df)-len(located)} unlocated reports excluded. Equirectangular map; Natural Earth land.")
    fig,ax=plt.subplots(figsize=(9,4.7)); percent=missing/len(df)*100
    bars=ax.bar(percent.index,percent.values,color=BLUE,width=.55)
    ax.set(ylim=(0,100),ylabel="Records missing measurement (%)",title=f"Measurements are unevenly available (denominator n={len(df):,})")
    for bar,label,count in zip(bars,percent,missing):
        ax.text(bar.get_x()+bar.get_width()/2,bar.get_height()+2,f"{label:.1f}% ({count}/{len(df)})",ha="center")
    save(fig,"05_missing_measurements.png", "Missing velocity means missing legacy vel; categories overlap.")
    # Sixth figure answers energy-over-time separately from event counts.
    fig, ax=plt.subplots(figsize=(9,4.7))
    q=df.groupby("year").impact_energy_kt.quantile([.25,.75]).unstack()
    ax.fill_between(q.index,q[.25],q[.75],color=BLUE,alpha=.2,label="Middle 50% of reports")
    ax.plot(annual.index,annual.median_energy_kt,color=BLUE,marker="o",markersize=3,label="Annual median")
    ax.set_yscale("log"); ax.set(xlabel="Year (UTC)",ylabel="Estimated impact energy (kt; log scale)",title=f"Typical reported energy varies across years (n={len(df):,})"); ax.legend()
    save(fig,"06_energy_over_time.png", "Band is the interquartile range, not a confidence interval; changing reporting limits comparisons.")
    return df, annual, result
