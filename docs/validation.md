# Checks

Python 3.12. Tested package versions are in requirements.txt. The project uses a local virtual environment; no global packages were changed.

## Data and analysis

Both notebooks ran successfully. The saved source hashes match. There are 914 raw and cleaned records, with no rows removed. The map uses 789 records and the altitude-energy test uses 571.

`python tests/check_outputs.py` checks the hashes, counts, annual totals, saved correlation, six figures, executed notebook outputs, and the report's 5-10 page limit. The correlation is recalculated from the CSV for comparison.

The main result is rho=-0.11601864800541133, p=0.005509328610123411. Without the maximum-energy event: n=570, rho=-0.11196768892572469, p=0.007456398882264026. These values did not change during the writing and formatting edits.

## Dashboard

`python tests/check_dashboard.py .` checks the full-range counts (914/789/125), year filtering, exact energy filtering at 441 kt, matching/map count totals, and the empty-result message.

The dashboard was also opened in a browser during the first build. The map, counts, table, filters, and energy scale rendered. The map outline is served locally. Hover text is set in app.py; the automated check does not test every hover.

PyArrow was pinned to 19.0.1 to work with NumPy 1.26.4.

## Report and figures

The report was rebuilt after the simpler writing and formatting changes. Its pages were rendered and inspected for readable text, tables, and figures. It uses basic black text and ruled tables. All six charts remain included. The normal and simulated-color chart sheets were inspected in the first build; chart data and PNGs were not changed in this edit.

The eight-slide outline has brief notes, with 6:30 for speaking and 1:30 for questions.

## Remaining

Peer feedback and a change made from it are still needed. The formatting edits and software checks do not meet that requirement. Nothing has been submitted to Canvas.
