"""Exercise the shipped lesson in real Chromium. Serve site/ before running."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

parser=argparse.ArgumentParser()
parser.add_argument('--url',default='http://127.0.0.1:8194/')
parser.add_argument('--browser',default='/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge')
args=parser.parse_args()
root=Path(__file__).resolve().parents[1]
checks=[]
scene_count=len(json.loads((root/'video/story.json').read_text()))
def passed(name):
    checks.append(name)
    print('PASS',name,flush=True)

with sync_playwright() as tool:
    browser=tool.chromium.launch(executable_path=args.browser,headless=True)
    page=browser.new_page(viewport={'width':1440,'height':980})
    errors=[]
    requests=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.on('request',lambda r:requests.append(r.url))
    page.goto(args.url+'?lang=en',wait_until='networkidle')
    assert 'Skew = 5 − 5 = 0'==page.locator('#skew').inner_text()
    assert len(page.locator('#chapters button').all())==scene_count
    assert not any('.mp4' in r or '.wasm' in r for r in requests)
    assert page.locator('#lesson-video').get_attribute('data-language')=='en'
    passed('English first visit selects localized film and defers video and Python bytes')
    page.select_option('#preset','recursive')
    assert len(page.locator('#rows tr').all())==16 and '7.5' in page.inner_text('#skew')
    page.click('#prev')
    assert 'level 2' in page.inner_text('#step')
    page.click('#next')
    page.select_option('#preset','teacher')
    assert page.inner_text('#skew')=='Skew = 9 − 7 = 2'
    passed('two-level tree, trace stages and six-sink preset')
    page.select_option('#preset','offset')
    page.fill('#x','2.45');page.fill('#y','1.04')
    assert page.locator('#y').evaluate('n=>n===document.activeElement')
    page.select_option('#language','zh')
    assert page.input_value('#x')=='2.45' and page.input_value('#y')=='1.04'
    page.fill('#y','9');assert page.get_attribute('#y','aria-invalid')=='true'
    page.select_option('#language','en')
    assert 'valid values' in page.inner_text('#diagnostic')
    page.fill('#y','1.04');assert page.inner_text('#diagnostic')==''
    page.locator('#diagram').scroll_into_view_if_needed()
    dot=page.locator('#diagram [data-sink="D"] circle').first.bounding_box()
    bbox=page.locator('#diagram').bounding_box()
    x=dot['x']+dot['width']/2;y=dot['y']+dot['height']/2
    page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+17.5*bbox['width']/480,y,steps=4);page.mouse.up()
    assert abs(float(page.input_value('#x'))-2.95)<1e-12 and page.input_value('#y')=='1.04'
    passed('focus, precise horizontal drag, localized invalid drafts and recovery')
    page.select_option('#preset','regular');page.fill('#delay','1e308')
    assert page.get_attribute('#delay','aria-invalid')=='true'
    page.select_option('#language','zh')
    assert '超出数值范围' in page.inner_text('#diagnostic') and page.get_attribute('#delay','aria-invalid')=='true'
    page.fill('#delay','3e307');assert page.inner_text('#diagnostic')==''
    previous=page.inner_text('#skew');page.select_option('#depth','2')
    assert page.inner_text('#skew')==previous and '超出数值范围' in page.inner_text('#diagnostic')
    page.select_option('#language','en');assert 'numeric range' in page.inner_text('#diagnostic')
    page.fill('#delay','1');assert page.inner_text('#diagnostic')=='' and page.input_value('#depth')=='2'
    page.click('#reset');assert page.input_value('#depth')=='1' and page.inner_text('#skew')=='Skew = 5 − 5 = 0'
    passed('rejected overflow drafts survive translation and depth changes recover atomically')
    page.click('#tryOffset');assert page.input_value('#x')=='10' and page.inner_text('#skew')=='Skew = 7 − 5 = 2'
    for i,answer in enumerate([3,5,7.5,2,9,.5]):
        box=page.locator('.question').nth(i)
        box.locator('input').fill(str(answer));box.locator('button').click()
        assert box.locator('button').evaluate('n=>n===document.activeElement')
    assert '6 / 6' in page.inner_text('#progress')
    page.reload();assert '6 / 6' in page.inner_text('#progress')
    passed('guided example, six numerical exercises, focus and persisted progress')
    for width in (375,390,768,1440):
        page.set_viewport_size({'width':width,'height':900})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        assert page.locator('#chapters button').nth(7).is_visible()
    passed('375 / 390 / 768 / 1440 layouts keep chapters accessible')
    page.goto(args.url+'reading/?lang=en')
    assert page.locator('[data-reading-lang="en"]').is_visible() and 'def solve' in page.inner_text('#code-reference')
    assert json.loads((root/'video/story.json').read_text())[0]['title']['en'] in page.inner_text('#transcript-en')
    page.select_option('#language','zh')
    assert page.locator('[data-reading-lang="zh"]').is_visible()
    passed('bilingual reading room with reference, fixtures and transcripts')
    page.goto(args.url+'python/?lang=en')
    def ready():
        page.wait_for_function('!document.querySelector("#run").disabled',timeout=60000)
    def contains(id,text):
        page.wait_for_function('([id,t])=>document.getElementById(id).textContent.includes(t)',arg=[id,text])
    ready();page.click('#run');contains('output','skew = 0.0');ready()
    page.select_option('#example','asymmetric');page.click('#run');contains('output','skew = 2.0');ready()
    page.fill('#code','raise ValueError("probe-error")');page.click('#run');contains('errors','probe-error');ready()
    page.fill('#code','while True: pass');page.click('#run');contains('errors','exceeded 5 seconds');ready()
    page.click('#run');page.click('#stop');contains('errors','stopped');ready()
    page.fill('#code','print("after-stop")');page.click('#run');contains('output','after-stop');ready()
    page.check('#live');page.fill('#code','print("live-probe")');contains('output','live-probe');ready()
    page.uncheck('#live');page.click('#back');page.go_back();ready()
    page.fill('#code','print("after-return")');page.click('#run');contains('output','after-return')
    passed('CPython golden and six-sink examples, exceptions, timeout, stop, live editing and back navigation')
    for script in ["localStorage.setItem('cts04-solved','{}');localStorage.setItem('cts04-language','bad')","Object.defineProperty(window,'localStorage',{get(){throw Error('denied')}})"]:
        ctx=browser.new_context();ctx.add_init_script(script);probe=ctx.new_page();probe.goto(args.url)
        assert '0 / 6' in probe.inner_text('#progress');probe.select_option('#preset','teacher');assert '9 − 7 = 2' in probe.inner_text('#skew');ctx.close()
    passed('malformed storage and unavailable storage')
    assert not errors,errors
    browser.close()
(root/'docs/qa/browser.json').write_text(json.dumps({'checks':checks,'browser':'Microsoft Edge headless','uncaught':errors,'result':'passed'},indent=2)+'\n')
