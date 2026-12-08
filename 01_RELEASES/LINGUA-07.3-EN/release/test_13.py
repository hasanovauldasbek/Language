from pathlib import Path
import json,csv,fitz
from playwright.sync_api import sync_playwright
P=Path(__file__).parent;html=(P/'Lingua-Studio-7.3-English.html').read_text();res=[]
def ck(t,v):
 assert v,t
 res.append(t)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);pg=b.new_page(viewport={'width':1366,'height':900});errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
 pg.evaluate("Object.defineProperty(window,'localStorage',{value:{_data:{},getItem(k){return this._data[k]??null},setItem(k,v){this._data[k]=String(v)},removeItem(k){delete this._data[k]}}})");pg.set_content(html)
 ck('home opens',pg.locator('h2').first.inner_text().startswith('ENGLISH 1.3'));ck('25 sections',pg.evaluate('sections.length===25'))
 for sec in pg.evaluate('sections.map(s=>s[0])'):
  pg.evaluate(f'go({json.dumps(sec)})');ck('view '+sec,pg.locator('h2').count()>0)
 pg.evaluate('open4(0)');ck('20 lesson options',pg.locator('#lesson4 option').count()==20);ck('8 rows',pg.locator('.phraseRow').count()==8);pg.screenshot(path=str(P/'app-preview.png'),full_page=True)
 pg.evaluate("mode4('finish');pass4()");ck('empty work blocked',pg.evaluate('!work4().passed'))
 pg.evaluate("mode4('recall')");pg.locator('#submit4').click();ck('empty answer blocked',pg.locator('#feedback4').inner_text()=='Введите ответ.');pg.locator('#answer4').fill('wrong');pg.locator('#submit4').click();ck('wrong attempt and due item',pg.evaluate('Q4.items["L4-01-01"].recall.miss===1&&due4().length===1'));ck('locked after attempt',pg.locator('#submit4').is_disabled())
 for mode in ['recall','context']:
  pg.evaluate(f'mode4("{mode}")')
  for i in range(8):
   pg.locator('#answer4').fill(pg.evaluate('current4().items[ii4].en'));pg.locator('#submit4').click();ck(f'{mode} {i+1} accepted',pg.evaluate(f'Q4.items[current4().items[ii4].id].{mode}.ok'));pg.locator('#next4').click()
 ck('8 items both modes',pg.evaluate('mastered4()===8'));ck('scheduled after both modes',pg.evaluate('current4().items.every(i=>Q4.items[i.id].due>Date.now())'))
 pg.evaluate("mode4('write')");pg.locator('#draft4').fill('We must decide today.');pg.locator('#revision4').fill('We must decide today and evaluate the improvement.');pg.locator('#explain4').fill('Decide is a verb; decision is a noun.');pg.evaluate("mode4('finish')");pg.locator('#self4').check();pg.evaluate('pass4()');ck('completed lesson accepted',pg.evaluate('work4().passed===true'))
 pg.evaluate("Q4.items['L4-01-01'].due=0;go('preview4')");pg.locator('#reviewAnswer4').fill('decide');pg.locator('#reviewCheck4').click();ck('review advances interval',pg.evaluate("Q4.items['L4-01-01'].step===2&&Q4.items['L4-01-01'].due>Date.now()+2*864e5"));pg.evaluate("Q4.items['L4-01-01'].due=0;reviewId4=null;render()");pg.locator('#reviewAnswer4').fill('bad');pg.locator('#reviewCheck4').click();ck('review failure resets pass',pg.evaluate("Q4.items['L4-01-01'].step===0&&!work4().passed"))
 ck('US spelling supported',pg.evaluate("correct4(M4.get('L4-02-07'),'analyze')"));ck('spaces case and punctuation normalised',pg.evaluate("norm4('  Make   A decision.  ')==='make a decision'"))
 pg.evaluate("go('plib4')");ck('all 160 entries',pg.locator('.phraseRow').count()==160);pg.locator('#search4').fill('decision');ck('search returns matches',pg.evaluate('match4().length>0&&match4().length<160'));pg.locator('#search4').fill('zxzzxxzz');ck('no matches',pg.locator('.phraseRow').count()==0)
 pg.evaluate('startDiag4();diagNext4()');ck('diagnostic blank blocked',pg.evaluate('di4===0'));pg.evaluate('diagNext4(true)')
 for i in range(1,40):
  q=pg.evaluate('D4.diagnostic[di4]');pg.locator('input[name=d4]').nth(q['options'].index(q['a'])).check();pg.evaluate('diagNext4()')
 ck('39/40 result',pg.evaluate('diagStats4().score===39'));ck('recommends missed lesson','Word families: action and result' in pg.locator('#stage').inner_text());ck('diagnostic 40 answers',pg.evaluate('Object.keys(Q4.diagnostic.answers).length===40'))
 pg.evaluate("go('clinic4')");pg.locator('#clinicSubmit4').click();ck('clinic blank blocked',pg.locator('#feedback4').inner_text()=='Введите ответ.');pg.locator('#clinicAnswer4').fill('We must decision today.');pg.locator('#clinicSubmit4').click();ck('clinic mistake recorded',pg.evaluate("!Q4.clinic['C4-01'].ok"));pg.evaluate('render()');pg.locator('#clinicAnswer4').fill('We must decide today.');pg.locator('#clinicSubmit4').click();ck('clinic corrected',pg.evaluate("Q4.clinic['C4-01'].ok&&Q4.clinic['C4-01'].tries===2"))
 ck('valid fourth profile',pg.evaluate('valid4(Q4)'));ck('invalid unknown item rejected',pg.evaluate("!valid4({...Q4,items:{BAD:{step:0,due:0}}})"));ck('invalid clinic rejected',pg.evaluate("!valid4({...Q4,clinic:{BAD:{ok:true,last:'',tries:1}}})"));ck('all four storage keys isolated',pg.evaluate('new Set([KEY,K2,K3,K4]).size===4'))
 pg.evaluate("go('pbackup4');dl=(name,data,type)=>window.payload=data;exportAll4()");data=json.loads(pg.evaluate('window.payload'));ck('exports four profiles',set(data)=={'schema','foundation','phonetics','vocabulary','phrases'} and data['schema']=='lingua.en.bundle.v3');pg.on('dialog',lambda d:d.accept())
 def upload(obj):
  pg.evaluate("$('feedback4').textContent=''");pg.locator('input[type=file]').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(obj).encode()});pg.wait_for_function("$('feedback4').textContent.length>0")
 pg.evaluate('Q4=empty4()');upload(data);ck('restored four profiles',pg.evaluate('mastered4()===8&&diagStats4().score===39&&Q4.clinic["C4-01"].ok'))
 for schema,keys in [('lingua.en.bundle.v2',['foundation','phonetics','vocabulary']),('lingua.en.bundle.v1',['foundation','phonetics'])]:
  upload({'schema':schema,**{k:data[k] for k in keys}});ck('legacy import '+schema+' preserves fourth profile',pg.evaluate('mastered4()===8&&Q4.clinic["C4-01"].ok'))
 upload(data['foundation']);ck('foundation import preserves fourth profile',pg.evaluate('mastered4()===8'));upload({'schema':'bad'});ck('invalid import leaves data unchanged',pg.evaluate('mastered4()===8') and 'Неподдерживаемый' in pg.locator('#feedback4').inner_text());pg.evaluate('Q4=empty4();Q4=JSON.parse(localStorage.getItem(K4));render()');ck('restore from simulated storage',pg.evaluate('valid4(Q4)&&mastered4()===8'))
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate('open4(19)');ck('mobile lesson no overflow',pg.evaluate('document.documentElement.scrollWidth<=innerWidth'));pg.screenshot(path=str(P/'app-mobile.png'),full_page=True);pg.evaluate("query4='';go('plib4')");ck('mobile phrase bank no overflow',pg.evaluate('document.documentElement.scrollWidth<=innerWidth'));pg.evaluate("go('clinic4')");ck('mobile clinic no overflow',pg.evaluate('document.documentElement.scrollWidth<=innerWidth'));ck('no browser page errors',not errs);b.close()
D=json.loads((P/'level4.json').read_text());items=[i for l in D['lessons'] for i in l['items']];ck('20 lessons x 8 target entries',len(D['lessons'])==20 and all(len(l['items'])==8 for l in D['lessons']));ck('160 distinct target entries and IDs',len(items)==len({i['en'].lower() for i in items})==len({i['id'] for i in items})==160);ck('all context blanks single and examples contain target',all(i['gap'].count('________')==1 and i['en'].lower() in i['example'].lower() for i in items));ck('40 independent diagnostic questions, two per theme',len(D['diagnostic'])==40 and all(q['a'] in q['options'] and len(set(q['options']))==2 for q in D['diagnostic']));ck('20 error clinic cases',len(D['clinic'])==20 and all(q['q']!=q['a'] and q['why'] for q in D['clinic']));ck('CSV matches bank',len(list(csv.DictReader((P/'Phrase-Bank-160.csv').open(encoding='utf-8-sig'))))==160)
for file,num in [('English-Level-04-100p.pdf',100),('English-Level-04-Error-Clinic-20p.pdf',20)]:
 doc=fitz.open(P/file);ck(file+' correct page count',len(doc)==num);ck(file+' all text within page boundaries',all(b[0]>=35 and b[2]<=p.rect.width-25 and b[1]>=15 and b[3]<=p.rect.height-8 for p in doc for b in p.get_text('blocks')));ck(file+' no replacement glyphs',all('\ufffd' not in p.get_text() for p in doc))
(P/'test-results-1.3.txt').write_text('\n'.join('PASS '+t for t in res)+f'\n{len(res)} checks passed. Chromium set_content; simulated localStorage and download. No real TTS/printer/file:// verification.\n');print(len(res),'PASS')
