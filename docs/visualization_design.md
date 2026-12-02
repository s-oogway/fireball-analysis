# Visualization story, rationale, accessibility, and bias

All values come from the saved CNEOS snapshot. Figures are generated in notebook 02 and saved as PNG at 180 dpi. The data uses 2000–2025 UTC dates. Static figures have titles, measurement units, and sample sizes or denominators. No nonmissing event is removed solely because its energy is extreme.

| Figure | Design rationale and interpretation | Bias / limitation |
|---|---|---|
| 01 Yearly count line | Ordered years suit a line. Visible markers show one annual aggregate; zero baseline preserves count comparisons. n=914 across 26 years. Counts range from 22 to 45. | The line connects annual summaries, not continuous observations. Changes may reflect sensors, release policies, and reporting. No population denominator or coverage adjustment is available. |
| 02 Log energy histogram | Equal-width log-spaced bins show a long positive tail without deleting the largest event. Median reference line shows a typical value: 0.20 kt. n=914; 0.048–441 kt. | Equal screen widths correspond to multiplicative energy ranges. Heights are counts per log bin, not density per kt. Bin choices change appearance. Rounded estimates have uncertainty. |
| 03 Altitude–energy scatter | Each point is a complete event (n=571); log energy reduces compression. No fitted line implies a physical prediction. The annotation reports the prespecified rank test. | 343 records are excluded for missing altitude. Overlap can hide points; transparency helps but does not fix selection. A weak association is not causal evidence. |
| 04 World scatter map | Signed longitude/latitude answer where events were reported. Equal-sized points avoid oversized extreme-event symbols. Cividis and logarithmic normalization encode energy; map n=789. Neutral land helps orientation. | 125 events have no coordinates. Equirectangular projection distorts area, especially near poles. Overlap and unmeasured detection effort prevent a geographic risk ranking. The static map is not an equal-area density map. |
| 05 Missingness bars | Common 0–100% axis supports comparison; bars label percentages and count/denominator. Location 13.7%, altitude 37.5%, velocity 61.9%; denominator 914. | Categories overlap and must not be added together. Availability says nothing by itself about why data is missing. Velocity refers specifically to the legacy field provided in this snapshot. |
| 06 Annual energy median and IQR | An extra chart directly answers energy over time. Median line and interquartile band avoid letting one extreme determine typical energy. The band is explicitly labeled; annual sample sizes are in annual_summary.csv. | IQR describes spread, not uncertainty in the median. Yearly samples are modest (22–45) and differently selected. No trend test or future extrapolation is claimed. |

## Colorblind-friendly check

Single-series charts use Okabe-Ito blue (#0072B2); line positions, markers, text labels, and axes carry the information without distinguishing hues. The energy map uses Cividis, an ordered blue-to-yellow palette. Its 256 sampled colors were simulated with colorspacious for protanomaly, deuteranomaly, and tritanomaly at severity 100. After sRGB clipping, all adjacent sampled luminance steps are non-decreasing in each simulation. These diagnostics are in `reports/accessibility_check.json` and the reproducible code is `src/check_accessibility.py`.

The six-chart normal and deuteranomaly contact sheets support visual inspection. A simulation is not a guarantee for every viewer. Numeric labels and the dashboard event table provide alternatives. Black text on white supports readability, and no red/green distinction is required. Transparency still reduces scatter visibility at small sizes; use the full-resolution PNGs in slides rather than the contact sheet.

## Story order

First show how many reports were recorded and what measurements are missing. Next explain the energy distribution and geographic locations. Then test the altitude relationship and show how typical energy varies by year. Finish with the dashboard and limits on inference. Do not present radiated versus estimated impact energy as an independent discovery; the source derives one from the other.
