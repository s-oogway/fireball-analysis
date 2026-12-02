# Validation evidence

Build date: December 1, 2026 (America/Los_Angeles). Python 3.12. Exact direct package versions are pinned in requirements.txt. The build environment is a project-local virtual environment; notebook kernels used the available Python 3.12 installation. No global packages were changed.

## Notebooks and data

Both notebooks were executed from the project root with nbclient, in order, with no error outputs. The raw-file SHA-256 is checked during cleaning. Both primary and supplemental snapshots have 914 records and API version 1.2. The cleaned CSV has 914 rows; no rows were removed. The primary raw response is preserved unchanged.

Results: 789 located reports, 571 altitude-energy pairs, median energy 0.20 kt (0.048–441 kt), median altitude 35.2 km (14.0–74.3 km), Spearman rho=-0.11601864800541133, two-sided p=0.005509328610123411. Sensitivity omitting the maximum-energy event: n=570, rho=-0.11196768892572469, p=0.007456398882264026.

## Dashboard checks

`python tests/check_dashboard.py .` uses Streamlit AppTest to verify:

- full-range counters 914/789/125 and 914 table rows;
- year-range filtering (2010–2015);
- consistent matching/map/missing counters;
- inclusive energy selection at exactly 441 kt;
- an empty result when that energy is combined with year 2000;
- the explicit empty-result message.

The local Streamlit server was also opened in a browser. The world map, point colors, kt colorbar, counters, yearly chart, filters, and event table rendered. `reports/dashboard_preview.jpg` records the map view. The bundled TopoJSON was served locally with static serving enabled. Browser inspection verifies the rendered interface; AppTest checks the filtering logic. Hover content is explicitly configured in app.py; automated tests do not simulate every hover.

A table dependency mismatch was found during verification and fixed by pinning PyArrow 19.0.1 with NumPy 1.26.4. Subsequent AppTest checks passed.

## Figures, accessibility, and report

All six PNGs were generated from the saved CSV. Normal and deuteranomaly contact sheets were visually inspected. colorspacious simulated the 256-color Cividis ramp under protanomaly, deuteranomaly, and tritanomaly at severity 100; adjacent luminance steps were non-decreasing in all three. See accessibility_check.json for the numerical diagnostic and its limitations.

The final report was regenerated as an eight-page PDF, rendered with Poppler, and visually inspected for page flow, readable figures/tables, clipping, and page numbering. The editable HTML contains the same sections. The timed presentation outline covers eight slides in 6:30 plus 1:30 for questions.

## Remaining human requirement

Real peer feedback, a revision made from it, and rehearsal remain pending. No software test or AI review substitutes for the required human feedback. Canvas submission is not performed by these checks.
