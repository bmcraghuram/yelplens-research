"""Render the actual unpublished local research draft; report actual page count."""
import base64
from pathlib import Path
import markdown
from playwright.sync_api import sync_playwright
from pypdf import PdfReader
from yelplens.common import ROOT,write_json

def main():
    source=ROOT/'research/reports/MANUSCRIPT_DRAFT.md'
    body=markdown.markdown(source.read_text(encoding='utf-8'),extensions=['tables','fenced_code'])
    figures=[]
    for name in ['sentiment_comparison','calibration_selective','topic_evolution','drift_timeline','update_policies','business_backtest']:
        path=ROOT/f'research/figures/main/{name}.png'
        figures.append('<figure><img src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'"><figcaption>'+name.replace('_',' ')+' — actual executed artifacts, observational study.</figcaption></figure>')
    css='''@page{size:A4;margin:13mm}body{font:10pt/1.25 Arial;color:#172c38}h1{font-size:19pt}h2{font-size:12pt;margin-top:16px;break-after:avoid}h3{font-size:11pt}table{width:100%;border-collapse:collapse;font-size:7.5pt;line-height:1.15}th,td{border-bottom:1px solid #ccd7de;text-align:left;padding:4px;overflow-wrap:anywhere}pre{white-space:pre-wrap;font-size:8pt}figure{break-inside:avoid;margin:10px 0}img{width:100%}figcaption{font-size:8pt;color:#536a77}a{color:#216687}'''
    html='<html><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+body+'<h2>Executed figures</h2>'+''.join(figures)+'</body></html>'
    output=ROOT/'research/reports/MANUSCRIPT_DRAFT.pdf';(ROOT/'research/reports/MANUSCRIPT_DRAFT.html').write_text(html,encoding='utf-8')
    executable=next(p for p in [Path('C:/Program Files/Google/Chrome/Application/chrome.exe'),Path('C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe')] if p.exists())
    with sync_playwright() as p:
        browser=p.chromium.launch(headless=True,executable_path=str(executable));page=browser.new_page();page.set_content(html,wait_until='load');page.pdf(path=str(output),format='A4',print_background=True,prefer_css_page_size=True);browser.close()
    pages=len(PdfReader(output).pages)
    write_json(ROOT/'runs/manuscript_render.json',{'status':'rendered','actual_pages':pages,'path':str(output.relative_to(ROOT)),'publication_status':'unpublished, unreviewed local draft; public dissemination approval not obtained'})
    print('Rendered actual manuscript pages:',pages)

if __name__=='__main__':main()
