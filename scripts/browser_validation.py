"""Exercise real local dashboard routes at desktop and mobile widths."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from yelplens.dashboard import PAGES
from yelplens.common import ROOT,write_json,read_json

def main():
    checks=[]
    dest=ROOT/'runs/browser';dest.mkdir(parents=True,exist_ok=True)
    candidates=[Path('C:/Program Files/Google/Chrome/Application/chrome.exe'),Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')]
    executable=next((p for p in candidates if p.exists()),None)
    try:
        with sync_playwright() as p:
            browser=p.chromium.launch(headless=True,**({'executable_path':str(executable)} if executable else {}))
            page=browser.new_page(); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
            for width in [1440,390]:
                page.set_viewport_size({'width':width,'height':900})
                for key,title in PAGES:
                    response=page.goto('http://127.0.0.1:8501/?page='+key,wait_until='networkidle')
                    assert response.status==200;assert page.locator('h2').inner_text()==title
                    assert page.locator('body').evaluate('(e)=>e.scrollWidth')<=width+1, f'Horizontal overflow: {key} at{width}'
                    checks.append({'page':key,'width':width,'status':response.status})
                    if key in ['sentiment','topics','drift','impact']:page.screenshot(path=str(dest/f'{key}_{width}.png'),full_page=True)
                page.screenshot(path=str(dest/f'limitations_{width}.png'),full_page=True)
            page.goto('http://127.0.0.1:8501/?page=trends')
            page.select_option('select[name=stage]','pilot');page.get_by_role('button',name='Apply').click();assert 'pilot' in page.url
            parity=[];filter_checks=[]
            if (ROOT/'research/results/main/sentiment.json').exists():
                summary=read_json(ROOT/'research/results/main/sentiment.json');page.goto('http://127.0.0.1:8501/?page=sentiment&stage=main',wait_until='networkidle')
                table_rows=page.locator('table').first.locator('tr').all()[1:]
                assert len(table_rows)==len(summary['results'])
                for row,expected in zip(table_rows,summary['results']):
                    cells=row.locator('td').all_inner_texts()
                    assert cells[:3]==[expected['model'],expected['split'],expected['group']]
                    assert int(cells[3])==expected['n'];assert abs(float(cells[4])-expected['macro_f1'])<=.000051
                    parity.append({'model':expected['model'],'split':expected['split'],'group':expected['group'],'n':expected['n'],'display_f1':cells[4]})
                import pandas as pd
                cohort=pd.read_parquet(ROOT/'data/processed/main.parquet',columns=['date','city','label','categories'])
                city=cohort.city.value_counts().index[0];expected=int(((cohort.city==city)&(cohort.date>='2021-01-01')&(cohort.date<'2022-01-01')&(cohort.label==0)).sum())
                page.goto('http://127.0.0.1:8501/?page=trends&stage=main',wait_until='networkidle');page.select_option('select[name=city]',city);page.fill('input[name=start]','2021-01-01');page.fill('input[name=end]','2021-12-31');page.select_option('select[name=sentiment]','0');page.fill('input[name=category]','Restaurants');page.get_by_role('button',name='Apply').click();page.wait_for_load_state('networkidle');assert f'{expected:,} reviews' in page.locator('body').inner_text();filter_checks.append({'filter':'date_city_category_sentiment','expected_n':expected,'passed':True})
                page.goto('http://127.0.0.1:8501/?page=topics&stage=main&topic_method=nmf&topic=2&start=2021-01-01&end=2021-12-31',wait_until='networkidle');assert 'Fixed' in page.content() or 'reference' in page.content();filter_checks.append({'filter':'topic_method_topic_date','passed':True})
                page.goto('http://127.0.0.1:8501/?page=calibration&stage=main&model=word_logistic&confidence=0.85',wait_until='networkidle');assert 'Exploratory display cutoff' in page.locator('body').inner_text();filter_checks.append({'filter':'model_confidence','passed':True})
                assert page.goto('http://127.0.0.1:8501/?page=calibration&confidence=invalid').status==400
                assert page.goto('http://127.0.0.1:8501/?page=unknown').status==400
            assert not errors,errors
            browser.close()
        report={'status':'passed','checks':checks,'javascript_errors':errors,'data_filters':filter_checks if filter_checks else 'real-data filters unavailable in this run','dashboard_metric_parity':parity,'scope':'desktop/mobile routes, actual populated artifacts, controls, invalid inputs, metric display parity where available'}
    except Exception as exc:
        report={'status':'blocked_or_failed','checks':checks,'error':str(exc)}
    write_json(ROOT/'runs/browser_validation.json',report)
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
