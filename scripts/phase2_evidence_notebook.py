"""Execute the Phase2 evidence notebook and render its local manuscript."""
import base64
import os
import sys
from pathlib import Path
import nbformat
from nbclient import NotebookClient
import markdown
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from yelplens.common import ROOT,write_json

def main():
    os.environ['JUPYTER_PATH']=str(ROOT/'runs/jupyter');os.environ['JUPYTER_RUNTIME_DIR']=str(ROOT/'runs/jupyter/runtime');os.environ['IPYTHONDIR']=str(ROOT/'runs/ipython')
    source=["from yelplens.common import ROOT,read_json\nfrom yelplens.phase2.core import OUT\nimport pandas as pd\nread_json(OUT/'confirmation_manifest.json')","from yelplens.verification import independent_metrics\nrows=[]\nfor r in read_json(OUT/'adaptation_confirmation.json')['results']:\n    p=pd.read_parquet(OUT/('confirmation_predictions_'+r['model']+'.parquet'))\n    rows.append({'model':r['model'],**independent_metrics(p.label,p.prediction,p[['p0','p1','p2']].to_numpy())})\npd.DataFrame(rows)","pd.DataFrame(read_json(OUT/'business.json')['results'])","pd.DataFrame(read_json(OUT/'monitoring.json')['overall'])","from yelplens.phase2.reporting import figures\nfrom IPython.display import Image,display\nfor name in figures():\n    display(Image(filename=str(ROOT/'research/figures/phase2'/(name+'.png'))))","from yelplens.phase2.verify import run\nresult=run()\n{'status':result['status'],'phase1_files_unchanged':result['phase1_files_unchanged'],'independent_confirmation_ci':result['independent_confirmation_difference_ci95']}"]
    nb=nbformat.v4.new_notebook(cells=[nbformat.v4.new_markdown_cell('# Phase 2 executed evidence\nOwner-only restricted evidence. Actual predictions and figures; rating proxies, same-era restaurant confirmation and exploratory business/drift analyses. Human annotation is not completed.')]+[nbformat.v4.new_code_cell(code) for code in source]);nb.metadata.kernelspec={'name':'yelplens','display_name':'YelpLens isolated CPU','language':'python'}
    nbformat.write(nb,ROOT/'notebooks/phase2_evidence.ipynb');NotebookClient(nb,kernel_name='yelplens',timeout=180,resources={'metadata':{'path':str(ROOT)}}).execute();nbformat.write(nb,ROOT/'notebooks/phase2_evidence_executed_LOCAL.ipynb')
    write_json(ROOT/'runs/phase2_notebook.json',{'status':'passed','executed_code_cells':sum(c.cell_type=='code' and c.execution_count is not None for c in nb.cells),'raw_text_displayed':False})
    report=ROOT/'research/reports/phase2';body=markdown.markdown((report/'MANUSCRIPT_DRAFT.md').read_text(encoding='utf-8'),extensions=['tables','fenced_code']);images=[]
    for name in ['confirmation_models','accuracy_efficiency','business_backtest','update_policies','drift_timeline','topic_prevalence']:
        image=ROOT/'research/figures/phase2'/(name+'.png');images.append('<figure><img src="data:image/png;base64,'+base64.b64encode(image.read_bytes()).decode()+'"><figcaption>'+name.replace('_',' ')+'</figcaption></figure>')
    html='<html><head><meta charset="utf-8"><style>@page{size:A4;margin:13mm}body{font:10pt/1.25 Arial}h1{font-size:18pt}h2{font-size:12pt;break-after:avoid}table{width:100%;font-size:7.5pt;border-collapse:collapse}td,th{border-bottom:1px solid #ccd;padding:3px;overflow-wrap:anywhere}pre{white-space:pre-wrap;font-size:7pt}figure{break-inside:avoid}img{width:100%}</style></head><body>'+body+'<h2>Executed figures</h2>'+''.join(images)+'</body></html>';(report/'MANUSCRIPT_DRAFT.html').write_text(html,encoding='utf-8')
    executable=next(p for p in [Path('C:/Program Files/Google/Chrome/Application/chrome.exe'),Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')] if p.exists())
    with sync_playwright() as driver:
        browser=driver.chromium.launch(headless=True,executable_path=str(executable));page=browser.new_page();page.set_content(html,wait_until='load');page.pdf(path=str(report/'MANUSCRIPT_DRAFT.pdf'),print_background=True,prefer_css_page_size=True);browser.close()
    pages=len(PdfReader(report/'MANUSCRIPT_DRAFT.pdf').pages);write_json(ROOT/'runs/phase2_manuscript.json',{'status':'rendered','actual_pages':pages,'publication_status':'unpublished local draft, not peer reviewed or approved for dissemination'});print('Phase2 notebook executed; manuscript actual pages:',pages)

if __name__=='__main__':main()
