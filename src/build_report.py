"""Build the editable HTML report and the plain PDF draft."""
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

page('Bright Fireballs Around the World',[
 p(f'CS 133 final project<br/>s-oogway<br/>Data downloaded: {date}'),
 h('1. Summary'),
 p('This project looks at 914 fireball reports from NASA/JPL CNEOS between 2000 and 2025. I looked at where the events were reported, how their estimated energy varies, and whether higher-energy events reach peak brightness at a different altitude.'),
 p('The median estimated energy is 0.20 kt, but the values range from 0.048 to 441 kt. There are 789 reports with a location and 571 with an altitude. The altitude-energy test finds a weak negative relationship: Spearman rho = -0.116, p = 0.00551. These results describe the available reports. They do not represent every meteor entering the atmosphere.'),
 h('2. Data and initial checks'),
 p('The source is NASA/JPL CNEOS Fireball and Bolide Reports [1,2]. The API query uses date-min=2000-01-01, date-max=2025-12-31, and sort=date. The response has 914 rows and 9 columns. Each row is one reported event at peak brightness. The API version is 1.2. The original response is saved in data/raw/fireballs.json, with the URL, download time, and checksum in download_metadata.json.'),
 table([['Column','Meaning / unit','Missing'],['date','Time of peak brightness, UTC','0'],['energy','Radiated energy, 10^10 joules','0'],['impact-e','Estimated impact energy, kt TNT equivalent','0'],['lat, lat-dir','Latitude in degrees; N or S','125 each'],['lon, lon-dir','Longitude in degrees; E or W','125 each'],['alt','Altitude above the geoid, km','343'],['vel','Reported velocity, km/s','566']],[95,320,85]),
 p('All nonmissing source values are strings. Missing values are JSON null. There are no duplicate rows, repeated dates, invalid coordinate ranges, or non-positive energy values in this snapshot. All dates parsed within the requested years.'),
 p('One source issue is velocity. The current documentation says the old velocity magnitude was removed, but this response still has vel [2,3]. It is kept as supplied and used only to count missing measurements. A second saved response includes velocity components for reference. It is not used to replace the primary data. The full dictionary is in docs/data_dictionary.md.')])

page('3. Cleaning and basic statistics',[
 p('Notebook 01 converts the dates to UTC datetimes and derives a year column. Energy, altitude, and velocity become numbers. Southern latitudes and western longitudes become negative coordinates. Both the original magnitudes and the signed coordinates are checked. The cleaned table is saved to data/processed/fireballs.csv.'),
 p('I kept all 914 rows. Missing location, altitude, and velocity values stay missing. There is no imputation. A chart or test only leaves out a row when a measurement it needs is unavailable. The code stops if it finds a parsing error, invalid value, or duplicate that needs review. The original JSON is kept unchanged, and its checksum is checked on reruns.'),
 table([['Measurement','Available','Median','Min - max'],['Impact energy (kt)','914','0.20','0.048 - 441'],['Altitude (km)','571','35.2','14.0 - 74.3'],['Reported velocity (km/s)','348','17.2','9.8 - 49.0']],[175,80,80,165]),
 p('Medians are useful here because a few large events pull up the average energy. The middle 50% of energy estimates is 0.11-0.41 kt. For altitude it is 29.6-40.7 km. The largest event is kept in the analysis; being unusually large does not make a value an error.'),
 image('05_missing_measurements.png',5.8),
 p('Missing data: location 125/914 (13.7%), altitude 343/914 (37.5%), and velocity 566/914 (61.9%). A bar chart makes these percentages easy to compare. Its axis starts at zero and ends at 100%. A record can be missing more than one measurement, so the bars should not be added together. The chart does not tell us why values are missing.')])

page('4. Counts and energy',[
 image('01_yearly_counts.png',4.2),
 p('The line chart follows the years in order, with one marker per year and a zero count baseline. There are 914 reports across 26 years. Annual counts range from 22 to 45. Changes in reporting or sensors could affect these counts, so this does not show that actual fireballs became more or less common.'),
 image('02_energy_histogram.png',4.2),
 p('The histogram uses 24 log-spaced bins and a log energy axis for all 914 reports. Most estimates are near the low end, while a few are much larger. The median is 0.20 kt. Equal plotted widths mean multiplicative energy ranges; bar heights are counts per log bin. Different bin choices could change the appearance.'),
 image('06_energy_over_time.png',4.2),
 p('Annual median energy ranges from 0.13 to 0.35 kt. The band shows the middle 50%, not a confidence interval. Medians help keep one extreme from dominating a year. There are only 22-45 reports per year, with potentially different reporting coverage, so I do not use this chart to predict a trend.')])

page('5. Locations and altitude',[
 image('04_world_map.png',5.6),
 p('The map uses 789 reports with coordinates. Another 125 reports have no location and cannot be plotted. Equal-sized points show the reported positions, while Cividis colors show energy on a log scale. This answers the location question directly. Reports appear over land and ocean, but overlap, missing data, and uneven coverage affect what is visible. The projection also stretches areas near the poles. This is not a regional risk map.'),
 image('03_altitude_energy.png',5.6),
 p('The scatter plot uses 571 reports with altitude and energy. The other 343 are left out because altitude is missing. A log energy axis makes the large range easier to see. There is a lot of scatter, with only a slight tendency for higher-energy reports to have lower peak altitudes. Overlapping points and missing altitude limit the picture. A fitted prediction line is not needed for this question.'),
 h('Color choices'),
 p('The charts use blue for a single series and Cividis for ordered energy values. Axes, labels, and point positions also carry information. Cividis was checked using protanomaly, deuteranomaly, and tritanomaly simulations. Its sampled brightness remained ordered in all three checks. This is a useful check, but it does not guarantee the colors work equally well for everyone. The dashboard table gives exact values too.')])

page('6. Statistical test and dashboard',[
 h('Spearman correlation'),
 p('I used a two-sided Spearman test between altitude at peak brightness and estimated impact energy. The null hypothesis is zero monotonic rank association. Spearman uses ranks and does not require energy to have a normal distribution. Only records with both measurements are used; location is not required.'),
 table([['Data used','n','rho','p-value'],['All complete pairs','571','-0.116019','0.00550933'],['Without largest-energy event','570','-0.111968','0.00745640']],[230,50,110,110]),
 p('The main p-value is below 0.05, but rho is close to zero. This means there is evidence of a weak negative association under the test assumptions, not a strong relationship. It does not show that energy causes a lower altitude. Leaving out the largest-energy event gives a similar result.'),
 p('SciPy uses an approximate p-value and average ranks for ties. The test treats events as independent. Reporting patterns could affect that assumption. Altitude is missing for 37.5% of reports, and those events may differ from the complete cases. Rounded measurements and other physical differences are not accounted for. The sensitivity check is reported alongside the original test, rather than used to pick a better p-value.'),
 h('Dashboard'),
 p('The Streamlit app loads the saved CSV. The year and estimated-energy filters apply to the Plotly world map, yearly count chart, and event table. Map hover shows the date, energy in kt, and altitude in km. A missing altitude is labeled "Not reported". The energy color scale stays the same when the filters change.'),
 p('At the full range, the counters show 914 matching reports, 789 on the map, and 125 without a location. Reports without coordinates still count in the yearly chart and appear in the table. The table can be downloaded as a CSV. If a filter has no matches, the app says so. The energy selector includes its endpoints and uses observed values; the slider positions are not a linear energy scale.'),
 p('The first notebook prepares the data. The second uses pandas, SciPy, and Matplotlib for the analysis and figures. app.py uses Streamlit and Plotly. Run python -m streamlit run app.py from the repository folder. The data and map outline are saved locally, so the app does not make a live NASA request.'),
 h('Peer feedback'),
 p('Peer feedback is still pending. The plan is to ask a classmate to try the filters, find an event altitude, and explain the missing-location count. Then record one comment, make a useful revision, and check it again. The form is in docs/peer_feedback.md. The current testing and layout changes are not a revision based on peer feedback.')])

page('7. Limitations and conclusions',[
 h('Bias and ethics'),
 p('CNEOS says this is not a complete list of fireballs [1]. It focuses on bright events reported from government sensors. The dataset does not give a consistent measure of observation coverage. That makes it hard to compare the true number of events between years or places. A blank area on the map does not mean that no events happened there.'),
 p('Missing data is another issue. There is no good reason to assume missing altitude is random. The correlation therefore applies to the 571 complete records and may not generalize to every report. Guessing missing coordinates would create unsupported map points, so I left them blank.'),
 p('Estimated impact energy is calculated from radiated energy using an empirical conversion described by CNEOS [1]. A relationship between those two columns would partly come from how they were made. I do not present that as a new discovery. Energy values are approximate, and the analysis does not have individual uncertainty ranges.'),
 p('Large events can dominate a mean or a linear chart. I kept them, used medians, and labeled the log scales. The figures give their sample sizes and units. The map shows positions at peak brightness, not necessarily ground-impact sites. These public records do not identify individuals, but exaggerated risk claims could still mislead people. This project does not predict future impacts or recommend meteor-watching times.'),
 h('Conclusion'),
 p('The reports cover locations around the world. Energy is very uneven: the median is 0.20 kt and the maximum is 441 kt. Counts and median energy vary by year, but reporting differences limit those comparisons. The altitude-energy test finds a weak negative association, with rho = -0.116 for 571 records. Better coverage information and fewer missing measurements would help explain these patterns.'),
 p('The project includes the raw data, cleaning notebook, analysis notebook, six figures, dashboard, and this report. The remaining step is peer feedback and a revision based on it.'),
 h('Sources'),
 p('[1] NASA/JPL CNEOS, Fireballs introduction.<br/>https://cneos.jpl.nasa.gov/fireballs/intro.html<br/>[2] NASA/JPL, Fireball Data API, version 1.2.<br/>https://ssd-api.jpl.nasa.gov/doc/fireball.html<br/>API query: https://ssd-api.jpl.nasa.gov/fireball.api?date-min=2000-01-01&amp;date-max=2025-12-31&amp;sort=date<br/>[3] CNEOS operational notes (velocity field).<br/>https://cneos.jpl.nasa.gov/fireballs/notes.html<br/>[4] Natural Earth land outlines, public domain.<br/>https://www.naturalearthdata.com/about/terms-of-use/'),
 p('Data and source notes downloaded/accessed '+date+'. Full URLs, checksums, and column definitions are saved with the project. The code has an MIT license; the source data and map files keep their own attribution.')])

styles=getSampleStyleSheet()
styles.add(ParagraphStyle(name='BodyCustom',fontName='Times-Roman',fontSize=11,leading=13.5,spaceAfter=7))
styles.add(ParagraphStyle(name='SectionCustom',fontName='Times-Bold',fontSize=12,leading=14,spaceBefore=6,spaceAfter=6,textColor=colors.black))
styles.add(ParagraphStyle(name='CellCustom',fontName='Times-Roman',fontSize=9,leading=11))
styles.add(ParagraphStyle(name='HeaderCellCustom',fontName='Times-Bold',fontSize=9,leading=11,textColor=colors.black))
styles['Title'].fontName='Times-Bold';styles['Title'].fontSize=15;styles['Title'].leading=18;styles['Title'].alignment=TA_LEFT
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
   t=Table(cells,colWidths=widths,hAlign='LEFT');t.setStyle(TableStyle([('LINEBELOW',(0,0),(-1,0),0.5,colors.black),('VALIGN',(0,0),(-1,-1),'TOP'),('LINEBELOW',(0,-1),(-1,-1),0.5,colors.black),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6)]))
   story.extend([t,Spacer(1,8)])
   body.append('<table>'+''.join('<tr>'+''.join(f'<{"th" if i==0 else "td"}>{html.escape(str(c))}</{"th" if i==0 else "td"}>' for c in row)+'</tr>' for i,row in enumerate(rows))+'</table>')
 html_pages.append('<section>'+''.join(body)+'</section>');story.append(PageBreak())
story.pop()
def footer(canvas,doc):
 canvas.saveState();canvas.setFont('Helvetica',8);canvas.setFillColor(colors.HexColor('#555555'))
 canvas.drawString(54,29,'CS 133 - Fireball project')
 canvas.drawRightString(558,29,str(doc.page));canvas.restoreState()
SimpleDocTemplate(str(ROOT/'reports/final_report_draft.pdf'),pagesize=letter,rightMargin=54,leftMargin=54,topMargin=40,bottomMargin=44,title='Bright Fireballs Around the World',author='s-oogway').build(story,onFirstPage=footer,onLaterPages=footer)
css='''body{font:16px/1.4 'Times New Roman',serif;color:#000;background:#fff;margin:32px auto;max-width:750px;padding:0 20px}section{margin:0 0 32px}h1{font-size:21px}h2{font-size:17px}img{display:block;width:80%;height:auto;margin:12px auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:5px;text-align:left;vertical-align:top}th{border-bottom:1px solid #000}tr:last-child td{border-bottom:1px solid #000}@media print{body{margin:0;max-width:none;padding:0}section{break-after:page}section:last-child{break-after:auto}}'''
(ROOT/'reports/final_report_draft.html').write_text('<!doctype html><html lang="en"><meta charset="utf-8"><title>Bright Fireballs Around the World - report draft</title><style>'+css+'</style><body>'+''.join(html_pages)+'</body></html>')
print('Report built')
