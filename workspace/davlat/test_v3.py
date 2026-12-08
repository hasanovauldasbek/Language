from pathlib import Path
import fitz,json
from playwright.sync_api import sync_playwright
P=Path(__file__).resolve().parent
checks=[]
def ok(name,cond):
 assert cond,name
 checks.append(name)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--disable-dev-shm-usage']); page=b.new_page(viewport={'width':1440,'height':1000}); errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 html=(P/'Davlat-Xizmati-PRO-3.html').read_text(); mode='real file localStorage'
 try:
  page.goto((P/'Davlat-Xizmati-PRO-3.html').as_uri(),timeout=5000);assert page.locator('nav button').count()==19;page.evaluate("localStorage.setItem('test','1');localStorage.removeItem('test')")
 except Exception:
  print('Fallback',errs,page.locator('nav button').count());page.close();page=b.new_page(viewport={'width':1440,'height':1000});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));mode='simulated localStorage';stub='<script>window.__mem={};Object.defineProperty(window,"localStorage",{value:{getItem:k=>window.__mem[k]||null,setItem:(k,v)=>window.__mem[k]=String(v)}})</script>';page.set_content(html.replace('<script>\n',stub+'<script>\n',1))
 print('NAV',page.locator('nav button').count(),errs);ok('19 navigation tabs',page.locator('nav button').count()==19)
 page.evaluate("go('fRoute')");ok('40 level options',page.locator('#flevel option').count()==40)
 page.evaluate('fPick(40);fFinish()');ok('level 40 cannot bypass level 1', 'текущей' in page.locator('#fmsg').inner_text())
 page.evaluate('fPick(1);fFinish()');ok('incomplete level cannot pass','Нужны' in page.locator('#fmsg').inner_text())
 page.evaluate("fCheck('B')");ok('wrong answer rejected',not page.evaluate('fRecord().quiz'))
 page.evaluate("fCheck('A')");ok('correct answer accepted',page.evaluate('fRecord().quiz'))
 page.locator('#f_first').fill('Китоб бор.');page.get_by_role('button',name='Сравнить три стандарта').click();ok('three models appear',page.get_by_text('Профессиональный / полный',exact=True).count()==1)
 page.evaluate("go('fExplain')");page.locator('#f_explain').fill('Сўз нарса номини билдиради.');page.locator('#f_gap').fill('Ҳаракатни ҳам билдиради.');page.locator('#f_again').fill('Югурмоқ — ҳаракат.');page.evaluate("go('fRevision')");page.locator('#f_final').fill('Столда китоб бор.');page.locator('#f_changes').fill('Жойни қўшдим.');page.locator('input[type=checkbox]').check();page.evaluate("go('fRoute');fFinish()")
 ok('level completion after required steps',page.evaluate('fNext()')==2)
 ok('review scheduled',page.evaluate('fRecord().due>Date.now()'))
 page.evaluate("fRecord().due=Date.now()-10;go('fExplain')");page.locator('#f_recall').fill('Сўз маъно билдиради.');page.evaluate('fReview()');ok('review interval advances',page.evaluate('fRecord().step')==1)
 page.locator('#script').select_option('lot');ok('separate Latin progress',page.evaluate('fNext()')==1);page.locator('#script').select_option('cyr');ok('Cyrillic progress retained',page.evaluate('fNext()')==2)
 page.evaluate("go('fResearch')");page.locator('#fcClaim').fill('80 foiz');page.locator('#fcSource').fill('Учебная таблица');page.locator('#fcLimit').fill('Причины неизвестны');page.get_by_role('button',name='Добавить запись').click();ok('research registry saves source',page.evaluate('fRoot().claims.length')==1)
 ok('research limits shown','Причины неизвестны' in page.locator('#view').inner_text());page.evaluate('fClaimRemove(0)');ok('research deletion works',page.evaluate('fRoot().claims.length')==0)
 page.locator('#researchDraft').fill('Учебный отчёт.');ok('research report draft stored',page.evaluate('rStore()[1]')=='Учебный отчёт.');ok('20 research sections',page.evaluate('R20.length')==20);ok('assembled report includes draft','Учебный отчёт.' in page.evaluate('rText()'));page.evaluate("go('fRoute');window.print=()=>{};fPrint()");ok('print includes exercise',page.evaluate("$('print').textContent.includes(fData().task)"))
 for tab in page.evaluate('tabs.map(x=>x[0])'):
  page.evaluate(f'go({json.dumps(tab)})');ok('render '+tab,bool(page.locator('#view').inner_text().strip()))
 page.evaluate("go('fRoute');fPick(40);fModels=true;render()");page.screenshot(path=str(P/'app-preview.png'))
 page.set_viewport_size({'width':390,'height':844});ok('mobile width',page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+1'));page.screenshot(path=str(P/'app-mobile.png'))
 ok('no JS errors',not errs);b.close()
for file in list(P.glob('*160p.pdf'))+list(P.glob('*Research-20p.pdf')):
 doc=fitz.open(file);expected=160 if '160p' in file.name else 20;ok(file.name+' page count',len(doc)==expected)
 for pg in doc:
  for x in pg.get_text('blocks'):
   if x[6]==0:assert x[0]>=35 and x[2]<=pg.rect.width-35 and x[3]<pg.rect.height-15,(file,pg.number,x)
 ok(file.name+' all text within margins',True)
 for idx in ([0,2,3,156,158,159] if expected==160 else [0,8,19]):doc[idx].get_pixmap(matrix=fitz.Matrix(1.1,1.1)).save(str(P/(file.stem+'-p'+str(idx+1)+'.png')))
(P/'test-results.txt').write_text('Storage: '+mode+'\n'+'\n'.join('PASS '+x for x in checks));print(len(checks),'checks passed;',mode)
