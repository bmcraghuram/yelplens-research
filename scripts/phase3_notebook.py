"""Execute a local notebook that reproduces tables/figures from verified artifacts."""
from __future__ import annotations
import os
import asyncio
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient
from yelplens.common import ROOT, write_json, filehash


def main():
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    output = ROOT / 'research/reports/phase3'
    output.mkdir(parents=True, exist_ok=True)
    history = ROOT / 'runs/phase3/ipython'
    history.mkdir(parents=True, exist_ok=True)
    os.environ['IPYTHONDIR'] = str(history)
    kernel_root = ROOT / 'runs/phase3/jupyter/kernels/yelplens-phase3'
    kernel_root.mkdir(parents=True, exist_ok=True)
    write_json(kernel_root / 'kernel.json', {'argv': [sys.executable, '-m', 'ipykernel_launcher', '-f', '{connection_file}'], 'display_name': 'YelpLens Phase3 CPU', 'language': 'python'})
    os.environ['JUPYTER_PATH'] = str(ROOT / 'runs/phase3/jupyter') + os.pathsep + os.environ.get('JUPYTER_PATH', '')
    book = nbformat.v4.new_notebook()
    book.cells = [
        nbformat.v4.new_markdown_cell('# YelpLens Phase 3: local executed evidence\n\nUnpublished, AI-assisted. Data-derived outputs stay local. The new restaurant cohort is below planned size; previously inspected cohorts remain exploratory. No review text or identifiers are printed.'),
        nbformat.v4.new_code_cell("from pathlib import Path\nimport os,json,pandas as pd\nimport matplotlib.pyplot as plt\nroot=Path(os.environ['YELPLENS_ROOT'])\nfolder=root/'research/results/phase3'\nevidence=json.loads((folder/'final_assessment.json').read_text())\nverification=json.loads((folder/'final_independent_verification.json').read_text())\nassert verification['status']=='passed'\nprint('Independent metric rows:',len(verification['metric_rows']))\nprint('New reviews:',evidence['new_reviews'],'new restaurants:',evidence['new_restaurants'])"),
        nbformat.v4.new_code_cell("frame=pd.DataFrame(evidence['results'])\nfresh=frame[frame.group=='new_restaurants_exploratory'].copy()\nfresh['variant']=fresh.model.str.replace(r'_(21|42|123)$','',regex=True)\ntable=fresh.groupby(['encoder','experiment','variant']).agg(n=('n','first'),macro_f1=('macro_f1','mean'),seed_sd=('macro_f1','std')).reset_index()\ndisplay(table)"),
        nbformat.v4.new_code_cell("chosen=table[(table.experiment=='adapted') & table.variant.str.contains('_3000')]\nfig,axis=plt.subplots(figsize=(10,5))\naxis.barh(chosen.variant,chosen.macro_f1)\naxis.set(xlabel='Mean macro-F1 over fixed seeds',xlim=(0,1),title='Exploratory new-restaurant replication')\nplt.tight_layout()\nplt.show()"),
        nbformat.v4.new_code_cell("display(pd.DataFrame(evidence['primary_contrasts']))\ndisplay(pd.DataFrame(evidence['hypotheses']))"),
        nbformat.v4.new_code_cell("topics=json.loads((folder/'full_topic_benchmark.json').read_text())\ndisplay(pd.DataFrame(topics['results']))\nbusiness=json.loads((folder/'business_encoder_sensitivity.json').read_text())\ndisplay(pd.DataFrame(business['results']).query('support == 5'))\ndisplay(pd.DataFrame(business['comparisons']).query('support == 5'))"),
        nbformat.v4.new_markdown_cell('Restaurant-cluster intervals are conditional on the selected models. Human annotations are pending. Topic coherence is a proxy. NLP business features are compared against strong rating baselines; no deployed revenue benefit is inferred. See the local contribution and sharing audits before using this evidence externally.'),
    ]
    book.metadata['kernelspec'] = {'name': 'yelplens-phase3', 'display_name': 'YelpLens Phase3 CPU', 'language': 'python'}
    previous = os.environ.get('YELPLENS_ROOT')
    os.environ['YELPLENS_ROOT'] = str(ROOT)
    try:
        result = NotebookClient(book, timeout=300, kernel_name='yelplens-phase3', resources={'metadata': {'path': str(ROOT)}}).execute()
    finally:
        if previous is None:
            os.environ.pop('YELPLENS_ROOT', None)
        else:
            os.environ['YELPLENS_ROOT'] = previous
    path = output / 'PHASE3_EXECUTED_RESEARCH.ipynb'
    nbformat.write(result, path)
    assert all(c.execution_count is not None for c in result.cells if c.cell_type == 'code')
    write_json(ROOT / 'runs/phase3/notebook_execution.json', {'status': 'passed', 'path': str(path.relative_to(ROOT)), 'sha256': filehash(path), 'executed_code_cells': sum(c.cell_type == 'code' for c in result.cells), 'scope': 'Actual kernel execution, local evidence only; no fabricated outputs'})
    print('Actual evidence notebook executed', flush=True)


if __name__ == '__main__':
    main()
