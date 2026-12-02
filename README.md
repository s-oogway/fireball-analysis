# Bright Fireballs Around the World

CS-133 Data Visualization final project. Author: **s-oogway (solo)**. Author #2 is unassigned; no work is attributed to a second author.

Explore NASA/JPL CNEOS Fireball and Bolide Reports for **2000–2025** using two executed notebooks, six static charts, and a Streamlit dashboard. Machine learning is outside scope.

## Questions and results

1. **Where were events reported?** 789 of 914 reports have coordinates; 125 are unlocated.
2. **How does estimated energy vary, including over time?** Median 0.20 kt, range 0.048–441 kt; annual medians range from 0.13 to 0.35 kt.
3. **Does energy relate to peak altitude?** Two-sided Spearman test on 571 complete records: rho = -0.116019, p = 0.00550933. This is a weak negative association, not a causal or predictive result.

CNEOS is incomplete. Recorded counts do not establish true incidence or regional risk. Estimated impact energy is calculated from radiated energy; their relationship is not an independent discovery.

## Start here: Steps 1 and 2

Open [01_download_and_clean.ipynb](notebooks/01_download_and_clean.ipynb). Saved outputs show the actual source audit and cleaning results, including all missing values, data types, duplicates, coordinate checks, and non-positive-energy checks. The source response has **914 rows and 9 columns**, all source nonmissing values are strings, and all rows are retained. Missing values are never imputed. The notebook saves [fireballs.csv](data/processed/fireballs.csv) separately from the raw JSON.

Read [the data dictionary](docs/data_dictionary.md) for every raw/cleaned column and its units. Download date, query, API version, and hashes are in [download_metadata.json](data/raw/download_metadata.json). The primary raw response remains byte-for-byte unchanged. Notebook reruns use the frozen snapshot and verify its hash; they download only when the primary snapshot is absent. To collect a new snapshot, use a new directory rather than overwriting this one.

## Run locally (Python 3.12)

Use Terminal in the repository root:

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m jupyter lab
```

If your `python3` already reports Python 3.12, use it in place of `python3.12`. Open notebook **01**, select Python 3, and Run All. Then do the same for notebook **02**. Their code is visible in the notebooks; reusable matching definitions are in `src/prepare.py` and `src/analyze.py`.

Start the dashboard from the repository root:

```bash
source .venv/bin/activate
python -m streamlit run app.py
```

On this Mac, you can also double-click **run_dashboard.command**. It creates `.venv` if necessary, installs the pinned packages, and starts Streamlit. The current project environment and verified data/figures are already available on the machine used for this build. Installation needs internet; afterward the dashboard uses local CSV and bundled map outlines, without live API requests or map-data downloads.

## Deliverables

| Component | File |
|---|---|
| Steps 1–2: download, audit, cleaning | [Notebook 01](notebooks/01_download_and_clean.ipynb) |
| Step 3: EDA, Spearman, six PNGs | [Notebook 02](notebooks/02_analysis_and_figures.ipynb) |
| Step 4: interactive map, counts, table | [app.py](app.py) |
| Step 5: eight-page report draft | [PDF](reports/final_report_draft.pdf), [editable HTML](reports/final_report_draft.html) |
| Eight-slide / eight-minute presentation outline | [Timed outline and speaker notes](reports/presentation_outline.txt) |
| Exact numerical results | [results.json](reports/results.json), [annual summary](data/processed/annual_summary.csv) |
| Chart choices, accessibility check, bias critique | [Visualization design](docs/visualization_design.md) |
| Human feedback form and revision plan | [Peer feedback log](docs/peer_feedback.md) |
| Verification evidence and commands | [Validation](docs/validation.md) |

## Static visualization story

The required set is yearly counts, a log-energy histogram, an altitude/energy scatter, a world map colored by energy, and missing-measurement percentages. A sixth chart shows annual median energy and IQR because yearly counts alone do not answer the energy-over-time question. All six PNGs are under [reports/figures](reports/figures/). They use Okabe-Ito blue or Cividis with explicit units and sample sizes. Design rationale and a separate bias critique for every chart are documented.

## Dashboard

Year and estimated-energy filters are inclusive and apply to all views. Map hover shows date, energy, and altitude (or “Not reported”). Separate counters distinguish matching reports, mapped reports, and missing locations. Yearly counts and the downloadable table retain unlocated records. Empty selections have an explicit message. Cividis colors use a fixed log-energy scale between filter states. Run from the root so Streamlit reads `.streamlit/config.toml` and serves the bundled geographic outline.

## Rebuild and check

```bash
# Run the two notebooks first, in order.
python src/check_accessibility.py
python src/build_report.py
python tests/check_dashboard.py .
python tests/check_outputs.py
```

The report generator produces an eight-page PDF and editable HTML. The presentation outline is a slide-by-slide plan with talking points and speaker notes, not a `.pptx` file. Use full-size figure PNGs when assembling the PowerPoint.

## Pending before final submission

- Obtain **real peer feedback**, record it, make at least one revision based on that comment, and retest. No peer feedback has been fabricated. Existing usability decisions and software tests do not satisfy that requirement.
- Review the draft and understand the notebook results; rehearse the presentation in 6:30, leaving 1:30 for questions.
- Keep your final GitHub changes visible and submit the link plus a truthful contribution statement to Canvas. This build does not submit to Canvas.

Suggested Canvas text after you review the work and finish peer review:

> I worked solo on the data preparation, statistical analysis, static visualizations, interactive dashboard, bias/ethics discussion, and repository documentation for Bright Fireballs Around the World. GitHub: https://github.com/s-oogway/fireball-analysis

Only submit that statement if it accurately describes your reviewed contribution. Do not claim a peer-feedback revision until it is recorded and implemented.

## Data source and licensing

[NASA/JPL CNEOS Fireball and Bolide Reports](https://cneos.jpl.nasa.gov/fireballs/), [exact API query](https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&date-max=2025-12-31&sort=date), [API documentation](https://ssd-api.jpl.nasa.gov/doc/fireball.html), [operational notes](https://cneos.jpl.nasa.gov/fireballs/notes.html).

The supplied response includes the legacy `vel` magnitude even though current documentation omits it. This discrepancy is documented rather than silently reinterpreted. A supplemental response with velocity components is preserved for audit; primary results use the exact requested response.

Natural Earth 1:110m land is a [public-domain geographic reference](https://www.naturalearthdata.com/about/terms-of-use/); the bundled Plotly map outline retains its upstream provenance. The MIT license applies to project code and does not relicense upstream datasets or libraries.
