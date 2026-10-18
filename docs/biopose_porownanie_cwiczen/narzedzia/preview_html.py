"""Optional local browser QA. Requires Playwright + system Chromium."""
from pathlib import Path
import json
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'00_przewodnik/research/podglad'
OUT.mkdir(parents=True,exist_ok=True)
records=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage'])
    for file in [ROOT/'index.html',*sorted(ROOT.glob('*/raport/raport.html'))]:
        page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
        errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
        # The preview sandbox disables file:// navigation; render the already
        # authorized local report text through Playwright's HTML input API.
        page.set_content(file.read_text(encoding='utf-8'),wait_until='load')
        state=page.evaluate('''() => ({overflow:document.documentElement.scrollWidth>innerWidth,images:[...document.images].map(i=>({loaded:i.complete&&i.naturalWidth>0,width:i.naturalWidth})),title:document.title})''')
        name='index' if file.name=='index.html' else file.parent.parent.name
        page.screenshot(path=str(OUT/(name+'_desktop.png')))
        if name=='06_fazy_i_roznice':
            page.locator('article img').first.scroll_into_view_if_needed()
            page.screenshot(path=str(OUT/'06_pipeline.png'))
        if file.name=='index.html':
            page.locator('#filter').fill('EvidenceCoach')
            assert page.locator('.card:visible').count()==1
            page.locator('#filter').fill('xyz_not_found')
            assert page.locator('#empty').is_visible()
            page.locator('#filter').fill('')
        if file.name!='index.html':
            page.locator('#theme').click()
            assert page.locator('body').evaluate("e=>e.classList.contains('night')")
            page.locator('#theme').click()
        page.set_viewport_size({'width':390,'height':844});page.evaluate('scrollTo(0,0)')
        mobile=page.evaluate('document.documentElement.scrollWidth>innerWidth')
        page.screenshot(path=str(OUT/(name+'_mobile.png')))
        records.append({'file':str(file.relative_to(ROOT)),'desktop':state,'mobile_overflow':mobile,'javascript_errors':errors})
        assert not state['overflow'] and not mobile and not errors
        assert all(i['loaded'] for i in state['images'])
        page.close()
    browser.close()
(OUT/'renderowanie.json').write_text(json.dumps(records,ensure_ascii=False,indent=2)+'\n')
print(json.dumps({'pages_rendered':len(records),'desktop_and_mobile':True,'errors':0}))
