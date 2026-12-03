"""Check consistency of delivered outputs against the saved source, not hard-coded answers."""
from pathlib import Path
import json, hashlib
import pandas as pd
import numpy as np
import nbformat
from scipy.stats import spearmanr
from pypdf import PdfReader

root=Path(__file__).resolve().parents[1]
metadata=json.loads((root/'data/raw/download_metadata.json').read_text())
for name,info in metadata['files'].items():
    assert hashlib.sha256((root/'data/raw'/name).read_bytes()).hexdigest()==info['sha256']
raw=json.loads((root/'data/raw/fireballs.json').read_text())
df=pd.read_csv(root/'data/processed/fireballs.csv',parse_dates=['date_utc'])
result=json.loads((root/'reports/results.json').read_text())
assert len(df)==int(raw['count'])==result['rows']
assert df.has_location.sum()==result['located_n']
pairs=df.dropna(subset=['altitude_km','impact_energy_kt'])
rho,p=spearmanr(pairs.altitude_km,pairs.impact_energy_kt)
assert len(pairs)==result['spearman']['n']
assert np.isclose(rho,result['spearman']['rho']) and np.isclose(p,result['spearman']['p_value'])
annual=pd.read_csv(root/'data/processed/annual_summary.csv')
assert annual.reported_events.sum()==len(df)
assert len(list((root/'reports/figures').glob('0*.png')))==6
for path in (root/'notebooks').glob('*.ipynb'):
    nb=nbformat.read(path,as_version=4)
    cells=[c for c in nb.cells if c.cell_type=='code']
    assert all(c.execution_count is not None for c in cells)
    assert not any(o.output_type=='error' for c in cells for o in c.outputs)
assert 5<=len(PdfReader(root/'reports/final_report_draft.pdf').pages)<=10
print('PASS: raw hashes, dataset counts, independent correlation recalculation, annual totals, charts, executed notebooks, report page limit.')
