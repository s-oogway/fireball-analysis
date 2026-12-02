"""Run from the repository root: python -m streamlit run app.py."""
from pathlib import Path
import numpy as np
import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="Bright Fireballs Around the World", page_icon="🌍", layout="wide")

@st.cache_data
def load_data():
    return pd.read_csv(ROOT / "data/processed/fireballs.csv", parse_dates=["date_utc"])

def filter_events(data, years, energies):
    return data.loc[data.year.between(*years) & data.impact_energy_kt.between(*energies)].copy()

st.title("Bright Fireballs Around the World")
st.caption("NASA/JPL CNEOS reports • 2000–2025 • A snapshot of reported bright events")
st.write("Explore reported locations and estimated impact energy. These records are incomplete and do not measure the risk of a future impact.")
try:
    data = load_data()
except FileNotFoundError:
    st.error("Missing saved CSV. Run notebooks/01_download_and_clean.ipynb first.")
    st.stop()

st.sidebar.header("Filter the reports")
years = st.sidebar.slider("Year range (UTC)", 2000, 2025, (2000, 2025), key="years")
energy_options = sorted(data.impact_energy_kt.dropna().unique().tolist())
energies = st.sidebar.select_slider("Estimated impact energy (kt)", options=energy_options,
    value=(energy_options[0], energy_options[-1]), format_func=lambda value: f"{value:g} kt", key="energies",
    help="Inclusive bounds. Positions follow the observed energy values; slider spacing is not a linear energy scale.")
st.sidebar.caption(f"Selected: {years[0]}–{years[1]} · {energies[0]:g}–{energies[1]:g} kt")
st.sidebar.markdown("**How to read this**\n\nkt means kilotons of TNT equivalent. Map colors use a logarithmic energy scale. Points have equal size. Missing locations are never guessed.")
filtered = filter_events(data, years, energies)
located = filtered.dropna(subset=["latitude_deg", "longitude_deg"])
missing_location = len(filtered) - len(located)
a,b,c = st.columns(3)
a.metric("Matching reports", f"{len(filtered):,}")
b.metric("Shown on map", f"{len(located):,}")
c.metric("Matching reports without location", f"{missing_location:,}")
st.caption(f"Filters apply to the map, yearly counts, and table. {missing_location:,} matching reports cannot appear on the map because their location is missing.")

st.subheader("Where events were reported")
if filtered.empty:
    st.info("No reports match these filters. Widen the year or energy range.")
elif located.empty:
    st.info("Matching reports have no coordinates. They still appear in the yearly counts and table below.")
else:
    mapped = located.assign(log_energy=np.log10(located.impact_energy_kt),
        date_label=located.date_utc.dt.strftime("%Y-%m-%d %H:%M:%S UTC"),
        altitude_label=located.altitude_km.map(lambda x: "Not reported" if pd.isna(x) else f"{x:g} km"))
    emin,emax=np.log10([data.impact_energy_kt.min(),data.impact_energy_kt.max()])
    fig=px.scatter_geo(mapped, lat="latitude_deg", lon="longitude_deg", color="log_energy",
        color_continuous_scale="Cividis", range_color=(emin,emax), projection="natural earth",
        custom_data=["date_label","impact_energy_kt","altitude_label"])
    fig.update_traces(marker={"size":7,"opacity":.85,"line":{"width":.4,"color":"#333333"}},
        hovertemplate="%{customdata[0]}<br>Estimated impact energy: %{customdata[1]:g} kt<br>Altitude: %{customdata[2]}<extra></extra>")
    ticks=np.array([.05,.1,1,10,100,441.])
    fig.update_layout(coloraxis_colorbar={"title":"Energy (kt)<br>log scale","tickvals":np.log10(ticks),"ticktext":[f"{v:g}" for v in ticks]},
        margin={"l":0,"r":0,"t":10,"b":0},height=460)
    fig.update_geos(showland=True, landcolor="#eeeeee", showocean=True, oceancolor="#f5f9fc", showcountries=False)
    st.plotly_chart(fig, width="stretch", config={"topojsonURL":"/app/static/","displaylogo":False})
st.caption("Reported positions at peak brightness. Map coverage and point overlap do not indicate true regional event rates. The color scale stays fixed when filters change.")

st.subheader("Reported events per year")
yearly=filtered.groupby("year").size().reindex(range(years[0],years[1]+1),fill_value=0).rename_axis("Year").reset_index(name="Reported events")
chart=px.line(yearly,x="Year",y="Reported events",markers=True,color_discrete_sequence=["#0072B2"])
chart.update_yaxes(rangemode="tozero");chart.update_layout(margin={"l":0,"r":0,"t":5,"b":0},height=280)
st.plotly_chart(chart,width="stretch",config={"displaylogo":False})
st.caption("Includes matching records with missing locations. Changes in reporting and measurement availability limit comparisons across years.")

st.subheader("Filtered event table")
st.dataframe(filtered.sort_values("date_utc",ascending=False),hide_index=True,width="stretch")
st.download_button("Download filtered CSV",filtered.to_csv(index=False).encode("utf-8"),file_name="filtered_fireballs.csv",mime="text/csv")
with st.expander("Data, implementation, and limitations"):
    st.markdown("""Source: [NASA/JPL CNEOS](https://cneos.jpl.nasa.gov/fireballs/) and [API documentation](https://ssd-api.jpl.nasa.gov/doc/fireball.html).

This app reads `data/processed/fireballs.csv` locally. No live API request is made. Land outlines are bundled for local use. Missing altitude appears as 'Not reported' in map hover. Blank table measurements are missing, not zero. The legacy velocity field is retained as supplied; see the dictionary for the documentation discrepancy.

Estimated impact energy is calculated from radiated energy. It is not an independent direct measurement. This exploratory dashboard does not forecast impacts or recommend observing times. Author: s-oogway (solo).""")
