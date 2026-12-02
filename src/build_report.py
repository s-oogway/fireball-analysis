"""Build the editable HTML report and the matching eight-page PDF draft."""
from pathlib import Path
import json
import html
from datetime import datetime
from zoneinfo import ZoneInfo
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image, PageBreak, Table, TableStyle

ROOT=Path(__file__).resolve().parents[1]
results=json.loads((ROOT/'reports/results.json').read_text())
meta=json.loads((ROOT/'data/raw/download_metadata.json').read_text())
date=datetime.fromisoformat(meta['downloaded_at_utc']).astimezone(ZoneInfo('America/Los_Angeles')).strftime('%B %d, %Y')
pages=[]
def page(title,items): pages.append((title,items))
def p(text): return ('p',text)
def h(text): return ('h',text)
def image(name,width=7): return ('img',(name,width))
def table(rows,widths=None): return ('table',(rows,widths))

page('1. Executive summary',[
 h('Bright Fireballs Around the World'),
 p(f'CS-133 Data Visualization final project | Author: s-oogway (solo)<br/>Final report draft | Snapshot downloaded {date} (Pacific time).'),
 p('This project studies NASA/JPL CNEOS Fireball and Bolide Reports for 2000-2025. I used the exact date-filtered API query in the project proposal and saved its original JSON response. The snapshot contains 914 reported events. The aim is to describe the available reports clearly, while showing where missing data and incomplete reporting limit the conclusions.'),
 h('Questions and main findings'),
 table([['Question','Evidence-based answer'],['Where have bright fireballs been reported?','789 records have coordinates. Reports appear across the world, including land and ocean. Another 125 cannot be placed on a map.'],['How does estimated energy vary?','Median 0.20 kt; range 0.048-441 kt. Most reports have relatively low energy, with a long upper tail. Annual medians range from 0.13 to 0.35 kt.'],['Do higher-energy events reach peak brightness at different altitudes?','Among 571 complete records, Spearman rho = -0.116 and two-sided p = 0.00551. This is a weak negative association.']],[170,330]),
 p('The largest recorded energy in this snapshot is 441 kt on February 15, 2013. I retained it rather than treating a physically large event as a cleaning error. Logarithmic axes and medians keep the event visible without allowing it to dominate every comparison. Altitude has a median of 35.2 km among the 571 available measurements, with a range of 14.0-74.3 km.'),
 h('What this project delivers'),
 p('Two executed Jupyter notebooks document the audit, cleaning, descriptive analysis, and statistical test. Six static PNG figures tell the visual story. A Streamlit dashboard reads the cleaned CSV, provides year and energy filters, and displays a Plotly map, annual counts, and an event table. The raw snapshot, metadata, data dictionary, and source code make the calculations reproducible.'),
 h('Scope and remaining review'),
 p('CNEOS is not a complete census of meteors. Recorded counts and map coverage cannot establish actual changes in event frequency or geographic risk. Estimated impact energy is derived from radiated energy. No machine learning, future-impact prediction, or meteor-watching recommendation is included. Real peer feedback and a revision made from that feedback are still pending; the report does not claim they have happened.')])

page('2. Dataset documentation and initial audit',[
 p('Source: NASA/JPL CNEOS Fireball and Bolide Reports [1-3]. The primary query requests date-min=2000-01-01, date-max=2025-12-31, and sort=date. It does not require a location or altitude and does not impose an energy threshold. The returned API signature identifies version 1.2. Download time and SHA-256 checksums are stored in data/raw/download_metadata.json; the primary response is data/raw/fireballs.json.'),
 h('Raw data dictionary: all nine fields'),
 table([['Raw field','Meaning and unit','Missing / 914'],['date','Peak-brightness date/time, GMT/UTC','0'],['energy','Total optical radiated energy, 10^10 J','0'],['impact-e','Estimated total impact energy, kt TNT equivalent','0'],['lat / lat-dir','Latitude magnitude (degrees) / N or S','125 each'],['lon / lon-dir','Longitude magnitude (degrees) / E or W','125 each'],['alt','Altitude above geoid at peak brightness, km','343'],['vel','Legacy reported velocity magnitude, km/s','566']],[95,325,80]),
 p('The raw table has 914 rows and nine columns. Nonmissing values arrive as strings and unavailable measurements are JSON null. Pandas initially reads all nine columns as object dtype. The JSON envelope contains signature, count, fields, and data. The ordered fields list determines the meaning of each position in a record array.'),
 h('Checks and obvious problems'),
 p('The audit found no exact duplicate rows, no repeated event timestamps, no partial coordinate/direction sets, no out-of-range coordinates, and no non-positive radiated or impact energy values. Dates parsed successfully and remained within the requested years. These checks do not prove measurements are correct: source rounding, unreported uncertainty, and missing measurements remain important.'),
 h('Velocity documentation discrepancy'),
 p('Current API documentation says the velocity magnitude was removed, and CNEOS operational notes describe removal from the web table [2,4]. The actual requested response still includes vel. I retain it as reported_velocity_km_s without claiming a reference-frame interpretation not guaranteed by the current docs. The velocity missingness figure refers to this supplied field. A separately preserved vel-comp=true response contains vx, vy, and vz entry-velocity components in km/s; it is available for audit but is not merged into the primary results.'),
 p('The complete raw and cleaned data dictionary is in docs/data_dictionary.md. Primary data provenance is NASA/JPL CNEOS. Natural Earth land outlines and a bundled Plotly map outline are display references, not additional fireball measurements. The repository MIT license applies to project code, with upstream attribution retained.')])

page('3. Cleaning decisions and descriptive statistics',[
 p('Notebook 01 performs strict, repeatable conversions. Peak-brightness timestamps become timezone-aware UTC datetimes; year is derived from that timestamp. Energy, altitude, and velocity strings become numeric values. Southern latitudes and western longitudes become negative signed coordinates. Raw coordinate magnitudes and final signed ranges are checked. A boolean has_location identifies complete signed coordinate pairs.'),
 p('No record was removed and no missing value was imputed. All 914 events remain in the CSV. Missing coordinates, altitudes, and velocities stay missing. A record is excluded only from a view or test requiring an unavailable measurement. Unexpected parse failures, invalid values, duplicates, or incomplete location sets stop the pipeline for review rather than being silently deleted. The original JSON is never overwritten; the notebook checks its recorded hash before cleaning.'),
 table([['Measurement','n available','Median','Range'],['Impact energy (kt)','914','0.20','0.048-441'],['Peak altitude (km)','571','35.2','14.0-74.3'],['Legacy velocity (km/s)','348','17.2','9.8-49.0']],[175,90,80,155]),
 p('For energy, the middle 50% runs from 0.11 to 0.41 kt. For altitude, it runs from 29.6 to 40.7 km. Medians, ranges, and quartiles are more useful here than an average dominated by a few large events. CSV files store text representations, so analysis and dashboard code explicitly parse date_utc when loading.'),
 image('05_missing_measurements.png',6.8),
 p('Figure 5. Missing location affects 125/914 records (13.7%); missing altitude affects 343/914 (37.5%); missing velocity affects 566/914 (61.9%). A shared zero-to-100% axis and direct labels support comparison. These categories overlap and should not be added. Availability does not establish why a measurement is missing or justify replacing it with zero.')])

page('4. EDA: reported counts and energy over time',[
 image('01_yearly_counts.png',6.0),
 p('Figure 1. A line and annual markers show 914 reports across 26 years. Recorded annual counts range from 22 in 2001 to 45 in 2005 and 2015. The zero baseline supports count comparison. Connecting the markers helps follow year order; it does not imply events were observed continuously between annual summaries. Counts describe the database and do not establish a physical increase or decrease in fireballs.'),
 image('06_energy_over_time.png',6.0),
 p('Figure 6. Annual median estimated energy and the interquartile range directly address variation over time. Annual medians range from 0.13 to 0.35 kt. The shaded band is the middle 50% of the recorded energies, not a confidence interval. Median energy does not simply follow the largest event: the 2013 median is 0.21 kt despite that year containing the 441 kt maximum.'),
 p('Annual sample sizes are only 22-45, and changes in sensor coverage, publication, or inclusion may affect the composition of reports. I do not fit a trend or extrapolate to future years. The annual_summary.csv table supplies each year\'s count, median, minimum, and maximum so readers can inspect the exact values behind these plots.')])

page('5. EDA: energy distribution and reported locations',[
 image('02_energy_histogram.png',6.0),
 p('Figure 2. The energy histogram uses 24 log-spaced bins and a logarithmic horizontal axis, retaining all 914 positive estimates. The dashed median line is 0.20 kt. The energy range spans nearly four orders of magnitude, so a linear display would compress most events at the low end. Equal plotted widths mean equal multiplicative ranges, and the heights are counts per log bin rather than density per kt. Bin selection still affects appearance.'),
 image('04_world_map.png',6.0),
 p('Figure 4. A world scatter map locates 789 reports using signed coordinates; 125 unlocated records are excluded only from the map. Equal-sized symbols encode location and a logarithmic Cividis color scale encodes estimated energy. Neutral Natural Earth land outlines provide orientation [5]. Reports occur over land and ocean; this is a description of recorded locations rather than an estimate of regional probability.'),
 p('An equirectangular projection distorts area, especially near the poles, and overlapping points can hide reports. Sensor exposure and release completeness are not available for normalization. A gap in this map cannot be called a safe area, and a cluster cannot be treated as a forecast of future impacts. The dashboard supplies exact hover values and a table to reduce reliance on color and overlap.')])

page('6. Statistical analysis: energy and peak altitude',[
 h('Prespecified test and sample'),
 p('I used a two-sided Spearman rank correlation between altitude at peak brightness and estimated impact energy. The null is zero monotonic rank association; the alternative is a nonzero association. The test uses 571 records with both measurements and excludes 343 missing-altitude records. No location is required. Spearman is appropriate for an exploratory monotonic comparison because energy is strongly skewed and normal-energy assumptions are unsuitable.'),
 image('03_altitude_energy.png',6.8),
 table([['Analysis','n','Spearman rho','Two-sided p'],['All complete altitude-energy pairs','571','-0.116019','0.00550933'],['Sensitivity: omit maximum-energy event','570','-0.111968','0.00745640']],[235,45,110,110]),
 p('The main result provides evidence against zero rank association under the test assumptions at a conventional 0.05 level. Its magnitude is small: higher estimated energy tends to accompany slightly lower peak altitude in these complete records, with substantial scatter. A small p-value does not make this a strong relationship, give the probability that the null is true, or establish a physical cause. I report both rho and p rather than treating significance as the conclusion.'),
 h('Limitations and sensitivity'),
 p('SciPy reports an asymptotic p-value using average ranks for ties. Events are treated as independent for the calculation, but reporting and measurement processes may create dependence or selection effects. Rounded and estimated measurements carry uncertainty not modeled by the test. Missing altitude may be related to the event itself; complete cases need not represent all reports or all actual fireballs.'),
 p('Removing the single largest-energy event gives rho=-0.112, so the weak negative direction is not solely a consequence of that event. This descriptive sensitivity check was not used to select a preferred p-value. Neither result controls for other physical properties or reporting conditions, and neither supports prediction of individual event altitude.')])

page('7. Interactive dashboard and implementation',[
 h('What the user can do'),
 p('The Streamlit app loads data/processed/fireballs.csv and requires no live NASA API request. A year-range slider and an estimated-energy range selector apply inclusive filters consistently to the map, yearly count chart, and event table. The energy selector uses observed values so endpoints can include the full data range; its positions are not a linear physical energy scale.'),
 p('The Plotly world map uses equal-sized points with a fixed logarithmic Cividis energy scale. Hover shows the UTC date/time, impact energy in kt, and reported altitude in km. A missing altitude is labeled "Not reported". The geographic outline is bundled and served locally. Three counters show matching reports, mapped reports, and matching reports missing a location. At full range these are 914, 789, and 125.'),
 p('The annual chart includes unlocated matching records, retains zero-count years in the chosen window, and starts its count axis at zero. The sortable event table includes every matching record and offers CSV download. If no records match, or if matching records all lack coordinates, explicit messages explain the state. Hover and the table provide numeric alternatives to interpreting colors.'),
 h('Code organization and reproduction'),
 table([['File / directory','Purpose'],['notebooks/01_download_and_clean.ipynb','Executed source audit, transformations, and CSV export'],['notebooks/02_analysis_and_figures.ipynb','Executed statistics, annual tables, six static charts'],['src/prepare.py and src/analyze.py','Reusable functions matching the notebook definitions'],['app.py and .streamlit/config.toml','Dashboard code and local map-serving configuration'],['data/raw and data/processed','Original snapshots/metadata; derived CSV and audit'],['reports and docs','Report, figures, results, dictionary, design notes, feedback log']],[245,255]),
 p('Run the notebooks in order, then run python -m streamlit run app.py from the repository root. The README gives the Python environment setup and a double-click Mac launcher. Package versions and validation details are recorded separately. The notebook definitions are visible to a reader; the reusable modules support scripted rebuilding.'),
 h('Feedback status and revision plan'),
 p('No human peer feedback was available when this draft was built. The project includes a five-task review protocol and an empty evidence table in docs/peer_feedback.md. A peer should try the filters, explain the difference between matching and mapped counts, and identify a missing altitude. The author must record a real comment, implement at least one useful change, retest it, and update this report and the GitHub history. Existing usability choices and software tests are not presented as peer feedback.')])

page('8. Bias, ethics, conclusions, and references',[
 h('Bias and ethical considerations'),
 p('Selection and coverage: CNEOS explicitly states that its list is incomplete and focuses on bright events [1]. Reports come from government sensor observations; the dataset does not provide a uniform exposure model. Therefore, raw counts cannot identify the true total number of events, changes in global incidence, or regional risk. Geographic coverage and missing coordinates may influence the apparent spatial pattern.'),
 p('Missingness: 37.5% of reports lack peak altitude, so the correlation describes a selected subset. No assumption that these measurements are missing at random is justified. Keeping missing values visible and reporting denominators avoids hiding this limitation. Velocity has both extensive missingness and a documentation discrepancy, so it is used only for an availability audit.'),
 p('Measurement and extreme events: energy estimates are approximate and span a wide range. CNEOS estimates total impact energy from optical radiated energy using an empirical conversion [1]. A strong relationship between those two columns would largely reflect construction, not an independent discovery. Extreme events stay visible on logarithmic scales; they are not removed just to improve a chart or statistical result.'),
 p('Communication: map points are reported peak-brightness positions, not ground-impact sites or a public-risk map. Logarithmic scales are labeled, units and exclusions are stated, and colorblind-friendly encoding is supplemented by labels and a table. Public event data does not identify individual people, but sensational or predictive wording could still mislead users. The dashboard makes no observing-time recommendation or future-impact forecast.'),
 h('Conclusions'),
 p('The available reports show worldwide locations, a strongly skewed energy distribution, and year-to-year variation in recorded counts and typical energy. Estimated energy has median 0.20 kt; the maximum is 441 kt. The altitude-energy relationship is statistically detectable but weak (rho=-0.116, n=571), and its interpretation is limited by missingness and selection. Better exposure information and measurement uncertainties would improve inference. The immediate next step is real peer review and a documented dashboard revision, followed by the GitHub push and course submission.'),
 h('References and provenance'),
 p('[1] NASA/JPL CNEOS. Fireballs: Introduction. https://cneos.jpl.nasa.gov/fireballs/intro.html<br/>[2] NASA/JPL SSD. Fireball Data API, v1.2. https://ssd-api.jpl.nasa.gov/doc/fireball.html<br/>[3] NASA/JPL. Fireball API query (2000-2025). https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&amp;date-max=2025-12-31&amp;sort=date<br/>[4] NASA/JPL CNEOS. Operational Notes. https://cneos.jpl.nasa.gov/fireballs/notes.html<br/>[5] Natural Earth. 1:110m land; public-domain terms. https://www.naturalearthdata.com/about/terms-of-use/<br/>All sources accessed for this build on '+date+'. Raw response hashes and full URLs are preserved in download_metadata.json. Brown et al. (2002), cited by CNEOS, provides the empirical energy conversion; this report relies on CNEOS\'s description rather than independently validating that model.')])

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyCustom',fontName='Helvetica',fontSize=10,leading=13,spaceAfter=8))
styles.add(ParagraphStyle(name='SectionCustom',fontName='Helvetica-Bold',fontSize=12,leading=15,spaceBefore=6,spaceAfter=7,textColor=colors.HexColor('#174B70')))
styles.add(ParagraphStyle(name='CellCustom',fontName='Helvetica',fontSize=8.5,leading=11))
styles.add(ParagraphStyle(name='HeaderCellCustom',fontName='Helvetica-Bold',fontSize=8.5,leading=11,textColor=colors.white))
styles['Title'].fontSize=19;styles['Title'].leading=23;styles['Title'].alignment=TA_LEFT
story=[];html_pages=[]
for title,items in pages:
 story.append(Paragraph(title,styles['Title']));body=['<h1>'+html.escape(title)+'</h1>']
 for kind,value in items:
  if kind in ['p','h']:
   story.append(Paragraph(value,styles['BodyCustom' if kind=='p' else 'SectionCustom']))
   tag='p' if kind=='p' else 'h2';body.append(f'<{tag}>{value}</{tag}>')
  elif kind=='img':
   name,width=value;path=ROOT/'reports/figures'/name
   from PIL import Image as PILImage
   w,hh=PILImage.open(path).size
   story.append(Image(str(path),width=width*72,height=width*72*hh/w));story.append(Spacer(1,5))
   body.append(f'<img src="figures/{name}" alt="{name}"/>')
  elif kind=='table':
   rows,widths=value
   cells=[[Paragraph(html.escape(str(c)),styles['HeaderCellCustom' if i==0 else 'CellCustom']) for c in row] for i,row in enumerate(rows)]
   t=Table(cells,colWidths=widths,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#174B70')),('VALIGN',(0,0),(-1,-1),'TOP'),('ROWBACKGROUNDS',(0,1),(-1,-1),[colors.HexColor('#F1F5F8'),colors.white]),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
   story.extend([t,Spacer(1,8)])
   body.append('<table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 else "td"}>{html.escape(str(c))}</{"th" if i==0 else "td"}>' for c in row)+'</tr>' for i,row in enumerate(rows))+'</table>')
 html_pages.append('<section>'+''.join(body)+'</section>');story.append(PageBreak())
story.pop()
def footer(canvas,doc):
 canvas.saveState();canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#555555'))
 canvas.drawString(54,29,'CS-133 | Bright Fireballs Around the World | Draft - peer review pending')
 canvas.drawRightString(558,29,str(doc.page));canvas.restoreState()
SimpleDocTemplate(str(ROOT/'reports/final_report_draft.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=40,bottomMargin=44,title='Bright Fireballs Around the World',author='s-oogway').build(story,onFirstPage=footer,onLaterPages=footer)
css='''body{font:15px/1.45 Arial,sans-serif;color:#17212b;background:#e8edf0;margin:0}section{background:white;max-width:850px;margin:24px auto;padding:40px}h1,h2{color:#174b70}h1{font-size:25px}h2{font-size:18px}img{width:100%;height:auto}table{border-collapse:collapse;width:100%;font-size:13px}td,th{padding:8px;text-align:left;vertical-align:top;border-bottom:1px solid #ddd}th{background:#174b70;color:white}@media print{body{background:white}section{margin:0;padding:0;break-after:page;max-width:none}section:last-child{break-after:auto}h1{font-size:22px}p{font-size:11px}img{max-height:250px;object-fit:contain}}'''
(ROOT/'reports/final_report_draft.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Bright Fireballs Around the World - report draft</title><style>'+css+'</style><body>'+''.join(html_pages)+'</body></html>')
print('Report built')
