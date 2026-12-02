# Bright Fireballs Around the World

CS 133 final project. s-oogway, working solo.

NASA/JPL CNEOS fireball reports from 2000-2025. There are 914 records. The project looks at reported locations, estimated energy over time, and the relationship between energy and altitude at peak brightness.

## Run

Python 3.12:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab
```

Run the notebooks in order. Then, from this folder:

```bash
python -m streamlit run app.py
```

On a Mac, `run_dashboard.command` also sets up the environment and starts the app. The dashboard uses the saved CSV and map files, so it does not need a live NASA request.

## Files

- `notebooks/01_download_and_clean.ipynb`: download, quality checks, cleaning, CSV export.
- `notebooks/02_analysis_and_figures.ipynb`: statistics and six charts.
- `app.py`: Streamlit dashboard with year and energy filters.
- `reports/final_report_draft.pdf`: report. The HTML copy is in the same folder.
- `reports/presentation_outline.txt`: eight slides and speaking notes.
- `reports/figures/`: chart PNGs.
- `data/raw/`: original responses and download details. Kept unchanged.
- `data/processed/`: cleaned CSV, audit, and annual summaries.
- `docs/`: dictionary, chart notes, testing, and peer-feedback form.
- `src/`: reusable analysis and report code.

## Results

789 reports have locations. Median energy is 0.20 kt, with a range of 0.048-441 kt. The altitude-energy Spearman test uses 571 records: rho = -0.116, p = 0.00551. This is a weak negative association. Reporting gaps and missing data limit what it means.

The dataset is incomplete. Counts do not show true event rates, and the map is not a risk forecast. Impact energy is estimated from radiated energy. No machine learning is used.

## Checks

```bash
python tests/check_outputs.py
python tests/check_dashboard.py .
```

To rebuild the report, run `python src/build_report.py`. The color checks are in `src/check_accessibility.py`.

## Still to do

Get peer feedback and make one change based on it. The feedback form is blank because no review has happened yet. Then update the report, rehearse, and submit the GitHub link with the contribution statement on Canvas.

## Sources

[NASA/JPL CNEOS](https://cneos.jpl.nasa.gov/fireballs/) | [API query](https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&date-max=2025-12-31&sort=date) | [API documentation](https://ssd-api.jpl.nasa.gov/doc/fireball.html)

The response still contains `vel`, although current docs omit it. The dictionary explains how that field is handled. Natural Earth land outlines are [public domain](https://www.naturalearthdata.com/about/terms-of-use/); a Plotly map outline is also bundled. The MIT license covers the project code, with attribution kept for source data and map files.
