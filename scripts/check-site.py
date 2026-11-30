from pathlib import Path
import json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
text=(root/'experiments-data.js').read_text(encoding='utf-8')
data=json.loads(text.removeprefix('window.CORE_EXPERIMENTS = ').strip().rstrip(';'))

def verify_rows(page,selector,expected,precision):
    rows=page.locator(selector+' tbody tr')
    assert rows.count()==len(expected),(selector,rows.count())
    for index,row in enumerate(expected):
        actual=rows.nth(index).locator('th,td').all_text_contents()
        assert actual==[row[0],*[f'{v:.{precision}f}' for v in row[1:]]],(selector,index,actual,row)

assert next(t for t in data['tables'] if t['key']=='prompt')['rows'][-1][1]==61.0
assert next(t for t in data['tables'] if t['key']=='cpt-volume')['rows'][2][0]=='CPT-29k'

with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1100})
    errors=[]
    page.on('pageerror',lambda error:errors.append(str(error)))
    page.goto((root/'index.html').as_uri())
    page.evaluate('document.fonts.ready')
    assert page.locator('#results .experiment-block').count()==10
    for table in data['tables']:
        verify_rows(page,'#exp-'+table['key']+' table',table['rows'],table['decimals'])
    for index,benchmark in enumerate(data['fewshot']['benchmarks']):
        page.locator(f'[data-benchmark="{index}"]').click()
        offset=1+index*5
        rows=[[row[0],*row[offset:offset+5]] for row in data['fewshot']['rows']]
        verify_rows(page,'#fewshot-table table',rows,1)
        assert page.locator('#fewshot-table thead th').all_text_contents()==['Method',*map(str,benchmark['sizes']),'Avg.']
        assert benchmark['name'] in page.locator('#fewshot-chart svg').get_attribute('aria-label')
    page.locator('[data-benchmark="1"]').click()
    assert page.locator('#fewshot-table tr.highlight').inner_text().split()==['CORE++','68.6','81.2','85.4','90.2','81.4']
    page.locator('[data-benchmark="1"]').press('ArrowRight')
    assert page.locator('[data-benchmark="2"]').get_attribute('aria-pressed')=='true'
    page.locator('[data-benchmark="1"]').click()
    page.locator('#results').scroll_into_view_if_needed()
    page.screenshot(path=str(root.parent/'tmp/corepp-experiments-desktop.png'))
    for width in [390,760,1024]:
        page.set_viewport_size({'width':width,'height':844})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),width
        if width==390:
            page.locator('#results').scroll_into_view_if_needed()
            page.screenshot(path=str(root.parent/'tmp/corepp-experiments-mobile.png'))
    page.locator('[data-zoom]').first.click()
    assert page.locator('dialog').is_visible()
    page.keyboard.press('Escape')
    assert not errors,errors
    print('PASS: all numeric cells in 10 tables; four benchmark selections; keyboard control; 3 responsive widths; figure zoom; no JS errors')
    browser.close()
