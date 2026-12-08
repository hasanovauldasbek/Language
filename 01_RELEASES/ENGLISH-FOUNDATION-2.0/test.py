from pathlib import Path
from playwright.sync_api import sync_playwright
import json,fitz
P=Path(__file__).parent; U=json.loads((P/'units.json').read_text()); checks=[]
def ck(ok,label):
 assert ok,label;checks.append(label)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);page=b.new_page(viewport={'width':1300,'height':900}); errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 # localStorage emulation for sandboxed file launch
 page.evaluate("""()=>{let s={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>s[k]??null,setItem:(k,v)=>s[k]=String(v),removeItem:k=>delete s[k]}})}""")
 page.set_content((P/'English-International-Foundation-2.0.html').read_text(),wait_until='domcontentloaded')
 ck(page.locator('#foundation').is_visible(),'Foundation opens'); ck(page.locator('#funit option').count()==10,'10 lesson choices'); ck(page.locator('[data-say]').count()==20,'20 cards for first unit'); page.screenshot(path=str(P/'app-preview.png'))
 def tab(t):page.locator(f'[data-ftab="{t}"]').click()
 tab('Mastery');ck(page.locator('#fpass').is_disabled(),'Unfinished mastery blocked')
 tab('Recall');page.locator('#fanswer').fill('bad');page.locator('#frecall button').click();ck('Целевой ответ' in page.locator('#frecallfeedback').inner_text(),'Wrong answer feedback');ck(page.locator('#fdue').inner_text()=='1','Wrong answer queued')
 tab('Review');page.locator('#fanswer').fill('name');page.locator('#frecall button').click();ck(page.locator('#fdue').inner_text()=='0','Successful review scheduled');ck(page.locator('#fknown').inner_text()=='1 / 200','Correct answer counted');
 tab('Recall');
 for w in U[0]['words']:
  page.locator('#fanswer').fill(w['en']);page.locator('#frecall button').click();page.locator('#fnext').click()
 ck(page.locator('#fknown').inner_text()=='20 / 200','20 words individually tested')
 for t,k,q in [('Reading','r','rq'),('Listening','l','lq'),('Grammar','g','gq')]:
  tab(t)
  for i,(_,a) in enumerate(U[0][q]):page.locator(f'[data-answer="{k}{i}"]').fill(a)
  page.locator('#fcheck').click();ck(page.locator('#fmsg').inner_text().startswith(f'{len(U[0][q])}/{len(U[0][q])}'),t+' exact answers checked')
  if t=='Listening':ck(page.locator('audio').count()==1,'Embedded audio control present')
 tab('Speaking');page.locator('#fspoken').check();tab('Writing');
 for k in ['draft','revision','explain']:page.locator('#f'+k).fill('Sample test text')
 tab('Mastery');ck(page.locator('#fpass').is_enabled(),'Mastery gates met');page.locator('#fpass').click();ck(page.locator('#fpassed').inner_text()=='1 / 10','Mastery recorded');
 for i in range(2,11):
  page.locator('#funit').select_option(str(i));ck(page.locator('[data-say]').count()==20,f'Unit {i}: 20 cards');tab('Listening');ck(page.locator('audio').get_attribute('src').startswith('data:audio/mpeg;base64,'),f'Unit {i}: audio source')
 page.locator('#funit').select_option('1');tab('Writing');ck(page.locator('#fdraft').input_value()=='Sample test text','Draft restored after switching units');
 for n in ['route','daily','words','unit','sources']:
  page.locator(f'[data-page="{n}"]').click();ck(page.locator('#'+n).is_visible(),'Prior center '+n+' opens')
 page.locator('[data-page="foundation"]').click();page.set_viewport_size({'width':390,'height':844});tab('Learn');ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Mobile width');page.screenshot(path=str(P/'app-mobile.png'));ck(not errors,'No uncaught JavaScript errors');b.close()
for name,count in [('English-International-Foundation-100p.pdf',100),('English-Foundation-Answer-Key-10p.pdf',10)]:
 d=fitz.open(P/name);ck(len(d)==count,name+' page count');ck(all(0<=line['bbox'][0] and line['bbox'][2]<=page.rect.width and 0<=line['bbox'][1] and line['bbox'][3]<=page.rect.height for page in d for block in page.get_text('dict')['blocks'] if 'lines'in block for line in block['lines']),name+' text bounds')
ck(len({w['en'].lower() for u in U for w in u['words']})==200,'200 unique word entries')
(P/'test-results.txt').write_text(f'{len(checks)} checks passed. Browser: set_content with emulated localStorage. No microphone, printer or full legacy regression tested.\n'+'\n'.join('PASS '+s for s in checks)+'\n');print(len(checks),'checks passed')
