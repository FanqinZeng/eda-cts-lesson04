"""Actual browser checks for lazy media, semantic language changes and playback."""
from pathlib import Path
import argparse,json
from playwright.sync_api import sync_playwright
p=argparse.ArgumentParser();p.add_argument('--repo',required=True);p.add_argument('--url',required=True);a=p.parse_args()
root=Path(a.repo).resolve();url=a.url.rstrip('/')+'/'
timeline=json.loads((root/'video/timeline.json').read_text());checks=[]
with sync_playwright() as play:
 browser=play.chromium.launch(executable_path='/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge',headless=True)
 try:
  for lang in ['en','zh']:
   context=browser.new_context(viewport={'width':1440,'height':1000})
   page=context.new_page();requests=[];errors=[]
   page.on('request',lambda r:requests.append(r.url))
   page.on('pageerror',lambda e:errors.append(str(e)))
   page.goto(url+'?lang='+lang,wait_until='networkidle')
   page.wait_for_function('(lang)=>document.querySelector("#lesson-video").dataset.language===lang',arg=lang)
   assert not [r for r in requests if '.mp4' in r],requests
   v=page.locator('#lesson-video')
   assert v.get_attribute('src').endswith('lesson.'+lang+'.mp4')
   assert page.locator('#chapters button').count()==len(timeline['scenes'])
   checks.append(lang+': correct initial film and voice; no MP4 requested before interaction')
   page.locator('#chapters button').nth(3).click()
   page.wait_for_function('document.querySelector("#lesson-video").readyState>=2')
   assert v.evaluate('(v)=>v.videoWidth')==1920
   assert abs(v.evaluate('(v)=>v.duration')-timeline['duration'])<.15
   page.wait_for_function('document.querySelector("#lesson-video").currentTime>20')
   v.evaluate('(v)=>v.pause()')
   before=v.evaluate('(v)=>v.currentTime')
   page.locator('#video-speed').select_option('1.5')
   page.locator('#caption-mode').select_option('off')
   other='zh' if lang=='en' else 'en'
   page.locator('#language').select_option(other)
   page.wait_for_function('(lang)=>document.querySelector("#lesson-video").dataset.language===lang',arg=other)
   assert abs(v.evaluate('(v)=>v.currentTime')-before)<.3
   assert v.evaluate('(v)=>v.playbackRate')==1.5
   assert v.evaluate('(v)=>v.paused')
   assert v.evaluate('(v)=>[...v.textTracks].every(t=>t.mode!=="showing")')
   assert page.locator('#download-video').get_attribute('href').endswith('lesson.'+other+'.mp4')
   page.locator('#caption-mode').select_option('bilingual')
   assert v.evaluate('(v)=>[...v.textTracks].some(t=>t.mode==="showing")')
   for width in [375,390,768,1440]:
    page.set_viewport_size({'width':width,'height':1000})
    assert page.evaluate('document.documentElement.scrollWidth<=innerWidth'),(lang,width)
    assert page.locator('#chapters').is_visible()
   assert not errors,errors
   checks.append(lang+': actual video seek/decode, semantic language time, pause/speed/captions, mobile chapters')
   context.close()
 finally:browser.close()
report={'status':'passed','base':url,'checks':checks,'actual_mp4_duration':timeline['duration'],'browser':'Microsoft Edge headless, isolated contexts','human_full_listening':'not performed','physical_touchscreen':'not tested'}
(root/'docs/qa/player.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print(json.dumps(report,ensure_ascii=False,indent=2))
