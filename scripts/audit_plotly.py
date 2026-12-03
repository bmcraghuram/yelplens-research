"""Parse saved Plotly JSON arguments without evaluating notebook JavaScript."""
import json
from pathlib import Path
from yelplens.common import ROOT,write_json

notebook=json.loads((ROOT/'Yelp JSON/CIS509_Team430_FinalProject (1).ipynb').read_text(encoding='utf-8'))
decoder=json.JSONDecoder();records=[]
for i,cell in enumerate(notebook['cells']):
    for output in cell.get('outputs',[]):
        html=''.join(output.get('data',{}).get('text/html',[]))
        marker='Plotly.newPlot('
        if marker not in html:continue
        body=html.split(marker,1)[1].lstrip()
        try:
            div,end=decoder.raw_decode(body);body=body[end:].lstrip().removeprefix(',').lstrip()
            traces,end=decoder.raw_decode(body);body=body[end:].lstrip().removeprefix(',').lstrip();layout,end=decoder.raw_decode(body)
            rec={'cell':i,'traces':traces,'layout':layout};records.append(rec)
        except ValueError as exc:
            records.append({'cell':i,'parse_error':str(exc)})
write_json(ROOT/'runs/original_plotly_audit.json',records)
for r in records:
    print('CELL',r['cell'],'ERROR',r.get('parse_error'),'TRACES',len(r.get('traces',[])))
    for t in r.get('traces',[]):
        print('TRACE',t.get('name'), 'X',t.get('x'),'Y',t.get('y'))
