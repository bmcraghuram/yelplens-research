"""Create and genuinely execute a QA/audit evidence notebook, not fake research."""
import json
import os
from pathlib import Path
import sys
import nbformat
from nbclient import NotebookClient
from yelplens.common import ROOT,write_json

def main():
    spec=ROOT/'runs/jupyter/kernels/yelplens';spec.mkdir(parents=True,exist_ok=True)
    write_json(spec/'kernel.json',{'argv':[sys.executable,'-m','ipykernel_launcher','-f','{connection_file}'],'display_name':'YelpLens isolated CPU','language':'python'})
    runtime=ROOT/'runs/jupyter/runtime';runtime.mkdir(exist_ok=True)
    os.environ['JUPYTER_PATH']=str(ROOT/'runs/jupyter');os.environ['JUPYTER_RUNTIME_DIR']=str(runtime)
    nb=nbformat.v4.new_notebook(cells=[
        nbformat.v4.new_markdown_cell('# YelpLens executed audit and software evidence\n\nThis notebook loads actual audit/QA artifacts. No synthetic fixture score is presented as research. Real-data experiments are blocked pending current permission.'),
        nbformat.v4.new_code_cell("from pathlib import Path\nimport json\nimport xml.etree.ElementTree as ET\nroot=Path.cwd()\nenv=json.loads((root/'runs/environment.json').read_text())\n{k:env[k] for k in ['architecture','cpu_physical','cpu_logical','threads','original_sha256','original_cells']}"),
        nbformat.v4.new_code_cell("suite=ET.parse(root/'runs/tests.xml').getroot().find('testsuite')\nqa={k:suite.attrib[k] for k in ['tests','failures','errors','skipped','time']}\nqa"),
        nbformat.v4.new_code_cell("browser=json.loads((root/'runs/browser_validation.json').read_text())\n{'browser_status':browser['status'],'route_width_checks':len(browser.get('checks',[])),'data_rich_filters':browser.get('data_filters')}"),
        nbformat.v4.new_code_cell("import matplotlib.pyplot as plt\ncounts=[int(qa['tests'])-int(qa['failures'])-int(qa['errors'])-int(qa['skipped']),int(qa['failures']),int(qa['errors']),int(qa['skipped'])]\nfig,ax=plt.subplots(figsize=(6,3),layout='constrained')\nax.bar(['Passed','Failed','Errors','Skipped'],counts,color=['#236b8e','#b95641','#d09a38','#8599a4'])\nax.set_title('Executed software QA counts — not research metrics')\nax.set_ylabel('Tests')\nout=root/'research/figures/qa';out.mkdir(parents=True,exist_ok=True)\nfor ext in ['png','svg','pdf']:fig.savefig(out/('executed_tests.'+ext),dpi=180)\nplt.show()"),
        nbformat.v4.new_code_cell("evidence=root/'research/results/main/sentiment.json'\nif evidence.exists():\n    print('Real results exist; run independent verification before interpretation.')\nelse:\n    print('No new real-data sentiment results exist. Source counts, cohort sizes, performance and effect intervals remain unavailable.')")])
    nb.metadata.kernelspec={'name':'yelplens','display_name':'YelpLens isolated CPU','language':'python'}
    source=ROOT/'notebooks/audit_evidence.ipynb';nbformat.write(nb,source)
    try:
        NotebookClient(nb,kernel_name='yelplens',timeout=120,resources={'metadata':{'path':str(ROOT)}}).execute()
        nbformat.write(nb,ROOT/'notebooks/audit_evidence_executed_LOCAL.ipynb')
        write_json(ROOT/'runs/notebook_execution.json',{'status':'passed','executed_code_cells':sum(c.cell_type=='code' and c.execution_count is not None for c in nb.cells),'scope':'actual audit/software evidence, not completed empirical research'})
    except Exception as exc:
        write_json(ROOT/'runs/notebook_execution.json',{'status':'blocked_or_failed','error':str(exc)});raise

if __name__=='__main__':main()
