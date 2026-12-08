from pathlib import Path
import json,re,fitz
from playwright.sync_api import sync_playwright
P=Path(__file__).parent; results=[]; failures=[]
STUB="<script>window.__store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>window.__store[k]||null,setItem:(k,v)=>window.__store[k]=v},configurable:true});</script>"
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required']);
 for n in range(1,26):
  pg=b.new_page(viewport={'width':1280,'height':900}); pe=[];pg.on('pageerror',lambda e:pe.append(str(e)))
  try:
   d=P/f'part{n:02}'; f=next(d.glob('Grand*.html')) if n==1 else next(d.glob('Grammar*.html')); raw=f.read_text(); U=json.loads(re.search(r'<script id="course"[^>]*>(.*?)</script>',raw,re.S)[1]); Q=[q for u in U for q in u['questions']]; K=re.search(r"K='(lingua\.[^']+)'",raw)[1]; assert len(Q)==260 and len(set(q['id'] for q in Q))==260
   pg.set_content(raw.replace('<body>','<body>'+STUB),timeout=15000);pg.locator('#continue').wait_for(timeout=5000)
   def nav(s):pg.locator('#nav button').get_by_text(s,exact=True).click(timeout=5000)
   nav('Практика');pg.locator('#response').fill('not a target answer');pg.locator('#checkAnswer').click();assert 'Не совпало' in pg.locator('#feedback').inner_text();nav('Повторение ошибок');pg.locator('#reviewNow').click();pg.locator('#response').fill(Q[0]['a']);pg.locator('#checkAnswer').click();assert 'Верно' in pg.locator('#feedback').inner_text();r=pg.evaluate('(k)=>JSON.parse(__store[k]).records["u01-01"]',K);assert r['first']==False and r['last']==True and r['attempts']==2
   nav('Практика');res=pg.evaluate('''()=>{const U=JSON.parse(document.getElementById('course').textContent),out=[];const $=id=>document.getElementById(id);for(const u of U){for(const typ of ['F','B','T','E','RQ','LQ','D']){const sel=$('unit');sel.value=u.n;sel.dispatchEvent(new Event('change'));document.querySelector('[data-mode="'+typ+'"]').click();for(const q of u.questions.filter(q=>q.typ===typ)){if(typ==='B'){const used=[];for(const w of q.a.split(' ')){const i=q.words.findIndex((x,i)=>x===w&&!used.includes(i));if(i<0)throw Error('bad word bank '+q.id);document.querySelector('[data-word="'+i+'"]').click();used.push(i)}}else{$('response').value=q.a} $('checkAnswer').click();out.push([q.id,$('feedback').textContent.startsWith('Верно.')]);$('nextQuestion').click()}}}return out}''');assert len(res)==230 and all(x[1] for x in res),str([x for x in res if not x[1]])
   nav('Итоговый экзамен');pg.locator('#grade').click();assert 'все 30' in pg.locator('#examResult').inner_text();xs=[q['a'] for q in Q if q['typ']=='X'];pg.evaluate('(xs)=>xs.forEach((v,i)=>document.getElementById("ex"+i).value=v)',xs);pg.locator('#grade').click();assert '30/30' in pg.locator('#examResult').inner_text() and 'Цель достигнута' in pg.locator('#examResult').inner_text();nav('Итоговый экзамен');xs[:2]=['bad','bad'];pg.evaluate('(xs)=>xs.forEach((v,i)=>document.getElementById("ex"+i).value=v)',xs);pg.locator('#grade').click();assert '28/30' in pg.locator('#examResult').inner_text() and 'Нужно повторение' in pg.locator('#examResult').inner_text()
   nav('Уроки');pg.locator('#writing').click();pg.locator('#first').fill('Draft');pg.locator('#second').fill('Revised');pg.locator('#explain').fill('Explanation');pg.locator('#saveDraft').click();assert 'сохранена' in pg.locator('#draftStatus').inner_text();nav('Практика');pg.locator('[data-mode="LQ"]').click();pg.locator('#clip').evaluate('(a)=>a.load()');pg.wait_for_function("document.getElementById('clip').readyState>=1",timeout=8000);assert pg.locator('#clip').evaluate('(a)=>a.duration>1');pg.locator('#speed').select_option('.75');assert pg.locator('#clip').evaluate('(a)=>a.playbackRate===.75')
   nav('Профиль');assert pg.locator('#stage').inner_text().count('Выполнено 23/23')==10;pg.set_viewport_size({'width':390,'height':844});nav('Уроки');assert pg.evaluate('document.documentElement.scrollWidth<=window.innerWidth');assert not pe,pe
   pc=0; aud=json.loads(re.search(r'<script id="audiobank"[^>]*>(.*?)</script>',raw,re.S)[1]);assert len(aud)==10
   for f in d.glob('*.pdf'):
    with fitz.open(f) as doc:
     assert len(doc)==(100 if '-100p' in f.name else 20)
     for pp in doc:
      blocks=[x for x in pp.get_text('blocks') if len(x)>6 and x[6]==0];assert blocks and all(x[0]>=30 and x[1]>=10 and x[2]<=pp.rect.width-27 and x[3]<=pp.rect.height-19 for x in blocks),f'{f.name} {pp.number+1}'
     pc+=len(doc)
   assert pc==120
   results.append(f'PASS {n:02}: 230 practice items; 30 exam keys; wrong/retry first attempt; exam incomplete/pass/topic threshold; writing draft; one audio decoded/speed; 10 embedded clips; mobile; no JS errors; 120 PDF pages/text bounds');print(results[-1],flush=True)
  except Exception as e:
   failures.append(f'FAIL {n:02}: {e}');print(failures[-1],flush=True)
  finally:pg.close()
  (P/'REGRESSION-COURSES.txt').write_text('\n'.join(results+failures)+'\n',encoding='utf8')
 b.close()
(P/'REGRESSION-COURSES.txt').write_text(f'{len(results)}/25 courses passed; {len(results)*230} practice items; {len(results)*30} exam keys; {len(results)*120} pages in passing courses.\n'+'\n'.join(results+failures)+'\nChromium set_content, simulated localStorage. One audio clip decoded per course. Full language review not performed.\n',encoding='utf8')
