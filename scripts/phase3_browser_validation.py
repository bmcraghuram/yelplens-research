"""Exercise the preserved app and new local views in a real desktop/mobile browser."""
from __future__ import annotations
from pathlib import Path
from playwright.sync_api import sync_playwright
from yelplens.common import ROOT, read_json, write_json
from yelplens.dashboard import PAGES as OLD_PAGES
from yelplens.phase3.dashboard import PAGES


def main():
    destination = ROOT / 'runs/browser_phase3'
    destination.mkdir(exist_ok=True)
    checks, parity, errors = [], [], []
    executable = next(p for p in [Path('C:/Program Files/Google/Chrome/Application/chrome.exe'), Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')] if p.exists())
    with sync_playwright() as driver:
        browser = driver.chromium.launch(headless=True, executable_path=str(executable))
        page = browser.new_page()
        page.on('pageerror', lambda error: errors.append(str(error)))
        for width in [1440, 390]:
            page.set_viewport_size({'width': width, 'height': 900})
            for key, title in OLD_PAGES + PAGES:
                response = page.goto('http://127.0.0.1:8502/?page=' + key, wait_until='networkidle')
                assert response.status == 200, (key, response.status)
                assert page.locator('h2').inner_text() == title
                assert page.locator('body').evaluate('(e)=>e.scrollWidth') <= width + 1, (key, width)
                checks.append({'page': key, 'width': width, 'status': 200})
                if key in ['p3_encoders', 'p3_topics', 'p3_hypotheses', 'p3_reliability']:
                    page.screenshot(path=str(destination / f'{key}_{width}.png'), full_page=True)
        evidence = read_json(ROOT / 'research/results/phase3/final_assessment.json')
        for key, experiment in [('p3_encoders', 'frozen'), ('p3_adaptation', 'adapted'), ('p3_neutral', 'neutral256')]:
            for group in ['new_restaurants_exploratory', 'inspected_temporal']:
                response = page.goto('http://127.0.0.1:8502/?page=' + key + '&encoder=minilm&group=' + group, wait_until='networkidle')
                assert response.status == 200
                expected = [r for r in evidence['results'] if r['encoder'] == 'minilm' and r['experiment'] == experiment and r['group'] == group]
                tables = page.locator('table')
                if not expected:
                    assert tables.count() == 0
                    continue
                headers = tables.first.locator('th').all_inner_texts()
                rows = tables.first.locator('tbody tr').all()
                assert len(rows) == len(expected)
                for htmlrow, truth in zip(rows, expected):
                    cells = dict(zip(headers, htmlrow.locator('td').all_inner_texts()))
                    assert cells['model'] == truth['model']
                    assert abs(float(cells['macro_f1']) - truth['macro_f1']) < .00000051
                    assert int(cells['n']) == truth['n']
                    parity.append({'page': key, 'group': group, 'model': truth['model'], 'status': 'passed'})
        for query in ['page=p3_unknown', 'page=p3_encoders&encoder=bad', 'page=p3_encoders&group=bad']:
            assert page.goto('http://127.0.0.1:8502/?' + query).status == 400
        assert not errors, errors
        browser.close()
    write_json(ROOT / 'runs/phase3/browser_validation.json', {'status': 'passed', 'route_checks': checks, 'numerical_parity': parity, 'javascript_errors': errors, 'views_are_local_only': True, 'annotation_submissions': 'none; actual human work is still required'})
    print('Real-browser checks passed:', len(checks), 'responsive routes;', len(parity), 'metric rows', flush=True)


if __name__ == '__main__':
    main()
