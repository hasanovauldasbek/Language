from pathlib import Path
from playwright.sync_api import sync_playwright
import threading,http.server,functools,fitz
P=Path(__file__).resolve().parent.parent
handler=functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(P));server=http.server.ThreadingHTTPServer(('127.0.0.1',0),handler);threading.Thread(target=server.serve_forever,daemon=True).start()
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']);page=b.new_page(viewport={'width':1440,'height':1000});errors=[];page.on('pageerror',lambda e:errors.append(str(e)));html=(P/'Davlat-Xizmati-PRO-2.html').read_text();stub='<script>window.__mem={};Object.defineProperty(window,\"localStorage\",{value:{getItem:k=>window.__mem[k]||null,setItem:(k,v)=>window.__mem[k]=String(v)}})</script>';page.set_content(html.replace('<script>\n',stub+'<script>\n',1))
 assert page.locator('nav button').count()==15
 page.evaluate("go('lab')");assert page.locator('#labFirst').count()==1
 page.locator('#labFirst').fill('Синов матни');page.get_by_role('button',name='Открыть три образца').click();assert page.get_by_text('03 / ПРОФЕССИОНАЛ ДАРАЖА',exact=True).count()==1
 page.locator('#labFinal').fill('Таҳрирланган матн');page.evaluate("criteria.forEach((_,i)=>labSet('score'+i,'5'));labScoreUI()")
 assert '30/30' in page.locator('#labScore').inner_text();page.get_by_role('button',name='Сохранить результат').click();assert 'сохранена' in page.locator('#labMsg').inner_text()
 page.evaluate("labSwitch('alternate')");assert page.locator('#labFirst').input_value()==''
 page.evaluate("labSwitch('main')");assert page.locator('#labFirst').input_value()=='Синов матни'
 page.locator('#script').select_option('lot');assert page.locator('#labFirst').input_value()==''
 page.locator('#script').select_option('cyr');assert page.locator('#labFirst').input_value()=='Синов матни'
 assert page.evaluate("JSON.parse(localStorage.getItem(KEY)).cyr.lab2.cases[1].main.first")== 'Синов матни'
 page.evaluate("go('drills')");page.locator('#dr0').fill('83,3');page.evaluate('drillCheck(0)');assert 'Верно' in page.locator('#drf0').inner_text();page.locator('#dr1').fill('6');page.evaluate('drillCheck(1)');assert 'Повторите' in page.locator('#drf1').inner_text()
 page.evaluate("go('wizard');wizardSet('title','Тест');wizardSet('facts','100 та');render()");assert '100 та' in page.evaluate('wizardText()');page.get_by_role('button',name='Открыть в редакторе').click();assert '100 та' in page.locator('#edit').input_value()
 page.evaluate("go('paper2');window.print=()=>{};labId=1;labMode='main';labPrint('blank')");assert '____' in page.locator('#print').text_content()
 for tab in ['home','diag','lesson','vocab','typing','models','editor','evidence','capstone','history','portfolio']:page.evaluate(f"go('{tab}')");assert page.locator('#view').inner_text().strip()
 page.evaluate("go('lab');labShow=true;render()");page.screenshot(path=str(P/'app-preview.png'),full_page=False)
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(P/'app-mobile.png'));assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1')
 assert not errors,errors
 b.close()
for f in P.glob('*120p.pdf'):
 d=fitz.open(f);assert len(d)==120
 for i,p in enumerate(d):
  for block in p.get_text('blocks'):
   if block[6]==0:assert block[0]>=30 and block[2]<=p.rect.width-25 and block[3]<p.rect.height-15,(f.name,i,block)
 for idx in [0,2,3,5,56,119]:
  p=d[idx];p.get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(str(P/f'{f.name[13:16]}-p{idx+1}.png'))
print('PASS: 15 tabs, case editing, script separation, simulated storage persistence, scoring, drills, builder, print content, mobile width, PDF pages and text bounds')
