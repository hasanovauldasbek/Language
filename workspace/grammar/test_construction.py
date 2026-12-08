from pathlib import Path
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent;logs=[]
def ck(ok,msg):
 assert ok,msg;logs.append('PASS '+msg)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1280,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)))
 stub="<script>window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]||null,setItem:(k,v)=>window.__store[k]=v},configurable:true});</script>"
 p.set_content((P/'CONSTRUCTION-LAB.html').read_text().replace('<body>','<body>'+stub));p.screenshot(path=str(P/'construction-lab-preview.png'),animations='disabled');ck(p.locator('#verb option').count()==48,'48 verb entries');p.locator('#test').click();p.locator('#v2').fill('wrong');p.locator('#v3').fill('wrong');p.locator('#check').click();ck('Не совпало' in p.locator('#feedback').inner_text(),'wrong answer');
 for i in range(48):
  p.locator('#verb').select_option(str(i));a=p.evaluate(f'verbs[{i}]');p.locator('#v2').fill(a[1].split(' / ')[0]);p.locator('#v3').fill(a[2].split(' / ')[0]);p.locator('#check').click();ck('Верно.' in p.locator('#feedback').inner_text(),f'verb {a[0]}')
 ck(p.evaluate('stats.v0.first===false && stats.v0.last===true'),'first attempt preserved');p.locator('[data-tab="modals"]').click()
 for i in range(12):
  a=p.evaluate(f'modals[{i}][3]');p.locator(f'[data-option="{a}"]').click();ck('Верно.' in p.locator('#feedback').inner_text(),f'modal {i+1}');p.locator('#next').click()
 p.locator('[data-tab="questions"]').click()
 for i in range(12):
  p.evaluate('''()=>{let w=shuffle(questions[q][1].split(' '),q),used=[];for(let t of questions[q][1].split(' ')){let i=w.findIndex((x,i)=>x.w===t&&!used.includes(i));document.querySelector(`[data-word="${i}"]`).click();used.push(i)}}''');p.locator('#check').click();ck('Верно.' in p.locator('#feedback').inner_text(),f'question {i+1}');p.locator('#next').click()
 p.locator('[data-tab="profile"]').click();ck('48/48' in p.locator('#stage').inner_text() and p.locator('#stage').inner_text().count('12/12')==2,'profile totals');p.set_viewport_size({'width':390,'height':844});ck(p.evaluate('document.documentElement.scrollWidth<=innerWidth'),'mobile layout');ck(not errors,'no JS errors');b.close()
(P/'construction-lab-tests.txt').write_text(f'{len(logs)} checks passed\n'+'\n'.join(logs)+'\nChromium set_content; storage simulated.\n');print(len(logs),'passed')
