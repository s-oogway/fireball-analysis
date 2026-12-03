from pathlib import Path
import sys
from streamlit.testing.v1 import AppTest
root=Path(sys.argv[1]).resolve()
at=AppTest.from_file(str(root/'app.py'),default_timeout=30).run()
assert not at.exception, at.exception
assert [m.value for m in at.metric]==['914','789','125']
assert len(at.dataframe[0].value)==914
at.slider(key='years').set_value((2010,2015)).run()
assert not at.exception
filtered=at.dataframe[0].value
assert filtered.year.between(2010,2015).all()
assert int(at.metric[0].value)==len(filtered)
assert int(at.metric[1].value)+int(at.metric[2].value)==len(filtered)
at.select_slider(key='energies').set_value((441.,441.)).run()
assert not at.exception
assert len(at.dataframe[0].value)==1
assert at.metric[0].value=='1'
at.slider(key='years').set_value((2000,2000)).run()
assert not at.exception and at.metric[0].value=='0'
assert any('No reports match' in item.value for item in at.info)
print('PASS: full-data counts, year range, inclusive singleton energy range, empty state, and map-count reconciliation.')
