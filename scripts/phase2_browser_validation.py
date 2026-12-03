"""Real browser checks and numerical parity for Phase2 and preserved Phase1 routes."""
from pathlib import Path
from playwright.sync_api import sync_playwright
from yelplens.common import ROOT,read_json,write_json
from yelplens.dashboard import PAGES

def main():
    evidence=ROOT/'research/results/phase2';dest=ROOT/'runs/browser_phase2';dest.mkdir(exist_ok=True);checks=[];parity=[];errors=[]
    executable=next(p for p in [Path('C:/Program Files/Google/Chrome/Application/chrome.exe'),Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')] if p.exists())
    with sync_playwright() as driver:
        browser=driver.chromium.launch(headless=True,executable_path=str(executable));page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
        for width in [1440,390]:
            page.set_viewport_size({'width':width,'height':900})
            for key,title in PAGES:
                response=page.goto('http://127.0.0.1:8501/?page='+key,wait_until='networkidle');assert response.status==200
                assert page.locator('h2').inner_text()==title
                assert page.locator('body').evaluate('(e)=>e.scrollWidth')<=width+1,(key,width)
                checks.append({'page':key,'width':width,'status':200})
                if key in ['p2_benchmark','p2_business','p2_topics','p2_risk']:page.screenshot(path=str(dest/f'{key}_{width}.png'),full_page=True)
        for route,name,columns in [('p2_benchmark','adaptation_confirmation',['model','n','macro_f1','balanced_accuracy','per_class_f1','nll','brier','ece','inference_seconds']),('p2_business','business',['model','eligible_rows','evaluated_rows','restaurants','future_outcome_coverage','mae','rmse','alert_precision','false_positive_rate','ranking_spearman','alerts','resolved_alerts','unresolved_alerts','precision_lower_bound','precision_upper_bound'])]:
            page.goto('http://127.0.0.1:8501/?page='+route,wait_until='networkidle');expected=read_json(evidence/(name+'.json'))['results']
            if route=='p2_business':expected=[r for r in expected if r['minimum_origin_reviews']==5]
            rows=page.locator('table').first.locator('tr').all()[1:];assert len(rows)==len(expected)
            for row,truth in zip(rows,expected):
                cells=row.locator('td').all_inner_texts();assert cells[0]==truth['model']
                for k,col in enumerate(columns):
                    if isinstance(truth.get(col),float):assert abs(float(cells[k])-truth[col])<=.00000051,(route,col)
                    elif isinstance(truth.get(col),int):assert int(cells[k])==truth[col],(route,col)
                parity.append({'page':route,'model':truth['model'],'status':'passed','numeric_tolerance':.00000051})
        page.goto('http://127.0.0.1:8501/?page=p2_business');page.select_option('select[name=support]','10');page.get_by_role('button',name='Apply research filter').click();assert 'support=10' in page.url
        page.goto('http://127.0.0.1:8501/?page=p2_topics&year=2020');assert page.locator('h3').count()==1 and '2020' in page.locator('h3').inner_text()
        page.goto('http://127.0.0.1:8501/?page=p2_detectors&detector=composite');assert page.locator('.plotly-graph-div').count()==1
        for annotator in ['A','B']:
            response=page.goto('http://127.0.0.1:8501/phase2/annotation?annotator='+annotator);assert response.status==200
            assert page.locator('select[name=sentiment]').count()==1 and page.locator('input[name=review_id]').count()==0
        assert page.goto('http://127.0.0.1:8501/?page=invalid').status==400
        assert not errors,errors
        browser.close()
    write_json(ROOT/'runs/phase2_browser.json',{'status':'passed','route_checks':checks,'numerical_parity':parity,'filters_checked':['business support','topic year','drift detector'],'annotation_forms':2,'browser_javascript_errors':errors,'annotation_submissions':'none; owner annotation records preserved'})
    print('Phase2 browser checks passed:',len(checks),'responsive routes;',len(parity),'metric rows')

if __name__=='__main__':main()
