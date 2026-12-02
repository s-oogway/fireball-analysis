# Chart notes

All six charts use the saved CSV. The PNGs are in `reports/figures/`.

| Chart | Why this chart | What to be careful about |
|---|---|---|
| Yearly counts | A line follows the years in order. Markers show each annual count; the axis starts at zero. 914 reports, 22-45 per year. | Reporting and sensor changes could affect the counts. They are not true incidence rates. |
| Energy histogram | Log energy and 24 log-spaced bins show the long tail without deleting large events. n=914; median 0.20 kt. | Bars count events per log bin, not density per kt. Bin choices affect the shape. |
| Altitude-energy scatter | Shows each complete pair. Log energy keeps most points from getting squeezed together. n=571. | 343 reports have no altitude. Points overlap. The weak relationship is not causal. |
| World map | Shows reported coordinates directly. Equal-size points show location; Cividis colors show log energy. n=789. | 125 reports cannot be mapped. The projection stretches areas near the poles. Overlap and unknown coverage make risk comparisons unreliable. |
| Missing-data bars | A 0-100% axis and labels make the percentages easy to compare. Location 13.7%, altitude 37.5%, velocity 61.9%, out of 914. | Categories overlap. This does not explain why measurements are missing. Velocity refers to the old vel field supplied in the response. |
| Annual energy | Median and middle-50% band show typical energy over time, with less influence from extremes. All 914 reports are used. | The band is not a confidence interval. Annual samples have 22-45 reports. Reporting differences limit trend claims. |

## Colors

Single-series charts use Okabe-Ito blue (#0072B2). The map uses Cividis. Labels, markers, axes, and the event table also help readers use the charts without relying only on color.

The Cividis ramp was checked with colorspacious for protanomaly, deuteranomaly, and tritanomaly at severity 100. The 256 sampled colors kept non-decreasing luminance after sRGB clipping in each check. Results are in `reports/accessibility_check.json`. Normal and deuteranomaly chart sheets were also inspected. This is a simulation, not a guarantee for every viewer.

## Order

Show the data gaps, counts and energy, map, and altitude test. Finish with the dashboard and limitations. Keep the extreme events, label the log axes, and state each sample size. Impact energy comes from radiated energy, so their relationship is not a new finding.
