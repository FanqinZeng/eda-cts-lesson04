"""Verify long bilingual captions remain readable without covering mobile diagrams."""
from pathlib import Path
import argparse,json
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--url',required=True);a=p.parse_args()
root=Path(a.repo).resolve();timeline=json.loads((root/'video/timeline.json').read_text())
all_units=[u for scene in timeline['scenes'] for u in scene['units']]
units=list({u['id']:u for u in [max(all_units,key=lambda u:len(u['text']['zh'])),max(all_units,key=lambda u:len(u['text']['en'])),all_units[-1]]}.values())
with sync_playwright() as t:
 b=t.chromium.launch(executable_path='/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',headless=True)
 page=b.new_page(viewport={'width':375,'height':900});page.goto(a.url+'?lang=en',wait_until='networkidle')
 region=page.locator('#inline-captions')
 assert region.count()==1,'Mobile needs an uncut caption region below the movie'
 page.locator('#chapters button').first.click();page.wait_for_function('document.querySelector("video").readyState>=2')
 for unit in units:
  page.locator('video').evaluate('(v,t)=>{v.pause();v.currentTime=t}',unit['start']+.5)
  page.wait_for_function("([zh,en])=>{const n=document.querySelector('#inline-captions');const flat=s=>s.split(/\\s+/).join('');return !n.hidden&&[zh,en].every(s=>flat(n.textContent).includes(flat(s)))}",arg=[unit['text']['zh'],unit['text']['en']])
  expected=unit['text'];actual=''.join(region.inner_text().split())
  for lang in ['zh','en']:assert ''.join(expected[lang].split()) in actual,(lang,actual)
  box=region.bounding_box();video=page.locator('video').bounding_box()
  assert box['y']>=video['y']+video['height']-1
  assert region.evaluate('(n)=>n.scrollWidth<=n.clientWidth && n.scrollHeight<=n.clientHeight')
 assert page.locator('#lesson-captions').evaluate('(n)=>n.track.mode')=='hidden'
 page.locator('#caption-mode').select_option('off');assert region.is_hidden()
 page.locator('#caption-mode').select_option('bilingual');assert region.is_visible()
 page.evaluate('''()=>{const b=document.createElement('button');b.id='fullscreen-test';b.textContent='Fullscreen test';b.onclick=()=>document.querySelector('video').requestFullscreen();document.querySelector('video').after(b)}''')
 page.locator('#fullscreen-test').click();page.wait_for_function('document.fullscreenElement && document.querySelector("#inline-captions").hidden && document.querySelector("#lesson-captions").track.mode==="showing"')
 assert region.is_hidden();assert page.locator('#lesson-captions').evaluate('(n)=>n.track.mode')=='showing'
 page.evaluate('document.exitFullscreen()');page.wait_for_function('!document.fullscreenElement')
 page.wait_for_function('!document.querySelector("#inline-captions").hidden')
 page.locator('#fullscreen-test').evaluate('(n)=>n.remove()')
 page.locator('video').scroll_into_view_if_needed();page.screenshot(path=str(root/'.qa/mobile-captions.png'))
 b.close()
report={'status':'passed','base':a.url,'checks':['longest Chinese, longest English and final bilingual cues complete at375px','caption box below unobstructed film, no text clipping','caption off and restored','native fullscreen captions restored, inline mode restored on exit']}
(root/'docs/qa/mobile-captions.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
