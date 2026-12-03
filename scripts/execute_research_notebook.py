"""Create and genuinely execute the real-research evidence notebook locally."""
import os
import sys
import nbformat
from nbclient import NotebookClient
from yelplens.common import ROOT,write_json

def main():
    if not (ROOT/'research/results/main/finalized.json').exists():raise RuntimeError('Finalize actual research first')
    spec=ROOT/'runs/jupyter/kernels/yelplens';spec.mkdir(parents=True,exist_ok=True)
    write_json(spec/'kernel.json',{'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'YelpLens isolated CPU','language':'python'})
    os.environ['JUPYTER_PATH']=str(ROOT/'runs/jupyter');os.environ['JUPYTER_RUNTIME_DIR']=str(ROOT/'runs/jupyter/runtime')
    (ROOT/'runs/ipython').mkdir(exist_ok=True);os.environ['IPYTHONDIR']=str(ROOT/'runs/ipython')
    cells=[nbformat.v4.new_markdown_cell('# YelpLens: executed real-data evidence\n\nActual frozen-cohort results. Rating-derived sentiment proxies; no fabricated notebook outputs. Raw review text/identifiers are not displayed. Local only pending applicable dissemination review.'),
        nbformat.v4.new_code_cell("from pathlib import Path\nimport json\nimport pandas as pd\nfrom yelplens.common import ROOT, read_json\nfrom yelplens.verification import independent_metrics\nresult=ROOT/'research/results/main'\nmanifest=read_json(ROOT/'data_manifest.json')\ncohort=read_json(result/'cohort.json')\n{'source_counts':manifest['stream']['counts'],'cohort':{k:cohort[k] for k in ['retained','restaurants','cities','date_min','date_max','fingerprint']}}"),
        nbformat.v4.new_code_cell("summary=read_json(result/'sentiment.json')\nrows=[{k:r.get(k) for k in ['model','group','n','macro_f1','accuracy','ece','nll','brier']} for r in summary['results'] if r['split']=='test']\npd.DataFrame(rows)"),
        nbformat.v4.new_code_cell("independent=[]\nfor name in ['word_logistic','contextual_logistic','fusion_logistic']:\n    frame=pd.read_parquet(result/f'predictions_{name}.parquet')\n    test=frame[(frame.split=='test')&~frame.unseen]\n    values=independent_metrics(test.label.to_numpy(),test.prediction.to_numpy(),test[['p0','p1','p2']].to_numpy())\n    independent.append({'model':name,'n':len(test),**{k:values[k] for k in ['macro_f1','accuracy','nll','brier']}})\npd.DataFrame(independent)"),
        nbformat.v4.new_code_cell("read_json(result/'statistical_intervals.json')"),
        nbformat.v4.new_code_cell("from yelplens.figures import generate\nfrom IPython.display import display,Image\nfigures=generate('main')\nfor name in figures:\n    display(Image(filename=str(ROOT/f'research/figures/main/{name}.png')))"),
        nbformat.v4.new_code_cell("pd.DataFrame(read_json(result/'impact.json')['results'])"),
        nbformat.v4.new_code_cell("{'verification':read_json(result/'verification.json')['status'],'extended':read_json(result/'extended_verification.json'),'adaptation_verification':read_json(result/'adaptation_verification.json')['status'],'human_annotations':0,'limitations':'No pandemic causality, deployment/revenue benefit, expert sentiment labels or unaided owner implementation is established.'}")]
    nb=nbformat.v4.new_notebook(cells=cells);nb.metadata.kernelspec={'name':'yelplens','display_name':'YelpLens isolated CPU','language':'python'}
    nbformat.write(nb,ROOT/'notebooks/research_evidence.ipynb')
    NotebookClient(nb,kernel_name='yelplens',timeout=180,resources={'metadata':{'path':str(ROOT)}}).execute()
    nbformat.write(nb,ROOT/'notebooks/research_evidence_executed_LOCAL.ipynb')
    write_json(ROOT/'runs/research_notebook_execution.json',{'status':'passed','executed_code_cells':sum(c.cell_type=='code' and c.execution_count is not None for c in nb.cells),'scope':'actual frozen-cohort results, independent recomputation and regenerated figures; no raw text displayed'})
    print('Actual research notebook executed successfully.')

if __name__=='__main__':main()
