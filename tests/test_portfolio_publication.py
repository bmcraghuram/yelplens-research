"""Publication transformations preserve numbers and genuine execution evidence."""
import importlib.util
from pathlib import Path

def module():
    spec=importlib.util.spec_from_file_location('portfolio_prep',Path(__file__).parents[1]/'scripts/prepare_private_portfolio.py');m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m

def test_publication_removes_known_identifiers_without_changing_metrics():
    m=module();fake='AbcDEFghiJKLmnopQRSTuv';assert len(fake)==22;m.SOURCE_IDS.add(fake)
    source={'macro_f1':.123456789,'n':17,'business_id':fake,'selected_businesses':[fake],'description':'fixture '+fake}
    result=m.clean_json(source)
    assert result['macro_f1']==source['macro_f1'] and result['n']==17
    assert 'business_id' not in result and fake not in str(result)
    assert source['business_id']==fake

def test_notebook_copy_preserves_execution_count_and_image_payload():
    m=module();source={'cells':[{'cell_type':'code','source':'print(17)','execution_count':5,'outputs':[{'output_type':'display_data','data':{'image/png':'unchanged-binary-fixture','text/plain':'actual figure'},'metadata':{}}]}]}
    result=m.clean_notebook(source)
    assert result['cells'][0]['execution_count']==5
    assert result['cells'][0]['outputs'][0]['data']['image/png']=='unchanged-binary-fixture'
    assert source['cells'][0]['outputs'][0]['data']['text/plain']=='actual figure'
