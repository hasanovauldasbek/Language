from pathlib import Path
import json,fitz,base64,csv,re,threading,http.server,functools
from playwright.sync_api import sync_playwright
P=Path(__file__).parent; U=json.loads((P/'av-data.json').read_text())['units']; D=json.loads((P/'av-data.json').read_text()); G=json.loads((P/'grammar-deep.json').read_text());Q=json.loads((P/'checkpoint-05.json').read_text());checks=[]
def ck(v,m):
 assert v,m;checks.append(m)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);page=b.new_page(viewport={'width':1440,'height':960});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(P)));threading.Thread(target=srv.serve_forever,daemon=True).start();mode='HTTP localhost (native localStorage)'
 try:
  page.goto(f'http://127.0.0.1:{srv.server_port}/English-International-2.4-Grammar.html',wait_until='domcontentloaded',timeout=8000)
  if not page.locator('#d5_funit').count():raise RuntimeError('blocked')
  page.evaluate('()=>{localStorage.setItem("testStorage","ok");localStorage.removeItem("testStorage")}')
 except Exception:
  mode='Chromium set_content with emulated localStorage';page=b.new_page(viewport={'width':1440,'height':960});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.evaluate("""()=>{let s={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>s[k]??null,setItem:(k,v)=>s[k]=String(v),removeItem:k=>delete s[k]}})}""");page.set_content((P/'English-International-2.4-Grammar.html').read_text(),wait_until='domcontentloaded')
 page.set_default_timeout(5000);ck(not errs,'No startup errors: '+str(errs));ck(page.locator('#grammar5').is_visible(),'Level 05 default');ck(page.locator('#d5_funit option').count()==10,'10 Level 05 units');ck(page.evaluate('()=>{let a=[...document.querySelectorAll("[id]")].map(x=>x.id);return new Set(a).size===a.length}'),'Unique DOM IDs')
 for u in U:
  page.locator('#d5_funit').select_option(str(u['id']));page.locator('[data-d5ftab="Learn"]').click();ck(page.locator('#d5_fcontent .tile').count()==20,f'Unit {u["id"]}: 20 word cards')
  for tab,k,qs in [('Reading','r',u['rq']),('Listening','l',u['lq']),('Grammar','g',u['gq'])]:
   page.locator(f'[data-d5ftab="{tab}"]').click()
   for i,(_,a) in enumerate(qs):page.locator(f'[data-d5answer="{k}{i}"]').fill(a)
   page.locator('#d5_fcheck').click();ck(page.locator('#d5_fmsg').inner_text().startswith(f'{len(qs)}/{len(qs)}'),f'Unit {u["id"]}: {tab} scoring')
  page.locator('[data-d5ftab="Writing"]').click();page.locator('#d5_fdraft').fill('First attempt.');page.locator('#d5_frevision').fill(u['model']);page.locator('#d5_fexplain').fill('My explanation.');page.locator('[data-d5ftab="Speaking"]').click();page.locator('#d5_fspoken').check();page.locator('[data-d5ftab="Mastery"]').click();ck(page.locator('#d5_fpass').is_disabled(),f'Unit {u["id"]}: incomplete mastery blocked')
 page.locator('#d5_funit').select_option('1');page.locator('[data-d5ftab="Recall"]').click()
 for w in U[0]['words'][:16]:
  page.locator('#d5_fanswer').fill('honor' if w['en']=='honour' else w['en']);page.locator('#d5_frecall button').click();ck('Верно' in page.locator('#d5_frecallfeedback').inner_text(),f'Recall {w["en"]}');page.locator('#d5_fnext').click()
 page.locator('[data-d5ftab="Mastery"]').click();ck(page.locator('#d5_fpass').is_enabled(),'Mastery unlocks');page.locator('#d5_fpass').click();ck(page.locator('#d5_fpassed').inner_text()=='1 / 10','Mastery saved')
 page.locator('[data-page="d5avstudio"]').click();ck(page.locator('#d5avstudio').is_visible(),'AV opens')
 for u in U:
  page.locator('#d5avunit').select_option(str(u['id']));ck(page.locator('#d5avtrans').is_hidden(),f'AV {u["id"]}: transcript hidden')
  for i,(_,a) in enumerate(u['questions']):page.locator('#d5avq'+str(i)).fill(a)
  page.locator('#d5avcheck').click();ck(page.locator('#d5avmsg').inner_text().startswith('3/3'),f'AV {u["id"]}: listening score')
 ck(page.locator('#d5avL').inner_text()=='10/10','AV stats')
 ck(page.locator('#d5avplayer').evaluate('async a=>{a.load();if(a.readyState>=1)return a.duration>0;return await new Promise(r=>{a.onloadedmetadata=()=>r(a.duration>0);a.onerror=()=>r(false);setTimeout(()=>r(false),4000)})}'),'MP3 decodes');page.locator('#d5avplayerrate').select_option('0.75');ck(page.locator('#d5avplayer').evaluate('(a)=>a.playbackRate')==.75,'Playback rate')
 page.locator('#d5avunit').select_option('1');page.locator('[data-d5av="spell"]').click();page.locator('#d5avspellinput').fill('artcle');page.locator('#d5avspellform button').click();ck('Исправьте' in page.locator('#d5avspellresult').inner_text(),'Wrong spelling');page.locator('[data-d5av="review"]').click();page.locator('#d5avspellinput').fill('article');page.locator('#d5avspellform button').click();ck('Верно' in page.locator('#d5avspellresult').inner_text(),'Correct spelling review');page.locator('#d5avnext').click();ck('Нет слов' in page.locator('#d5avcontent').inner_text(),'Review rescheduled')
 page.locator('[data-d5av="speak"]').click();page.locator('#d5avdraft').fill('The device is new.');page.locator('#d5avself').check();page.locator('#d5avsavespeak').click();ck(page.locator('#d5avS').inner_text()=='1/10','Speaking self-assessment');page.locator('#d5avunit').select_option('2');page.locator('#d5avunit').select_option('1');ck(page.locator('#d5avdraft').input_value()=='The device is new.','Draft restored')
 page.locator('[data-d5av="library"]').click();page.locator('#d5avfile').set_input_files(str(P/'audio/dialogue-01.mp3'));ck(page.locator('#d5avlocal').get_attribute('src').startswith('blob:'),'User audio import')
 # New grammar laboratory
 page.locator('[data-page="grammar-deep"]').click();ck(page.locator('#grammar-deep').is_visible(),'Grammar Deep Lab opens');page.screenshot(path=str(P/'app-preview.png'))
 for g in G:
  page.locator('#gdUnit').select_option(str(g['id']));page.locator('[data-gdtab="theory"]').click();ck(page.locator('#gdBody .tile').count()==4,f'Unit {g["id"]}: 4 contrasts');page.locator('[data-gdtab="practice"]').click()
  for j,q in enumerate(g['questions']):
   loc=page.locator('[data-gdcheck="'+q['id']+'"]');ans=(q['answer']+1)%3 if g['id']==1 and j==0 else q['answer'];page.locator(f'input[name="gd_{q["id"]}"][value="{ans}"]').check();loc.click();ck(q['why'] in page.locator('[data-gdfeedback="'+q['id']+'"]').inner_text(),f'Grammar {q["id"]}: explanation');ck(loc.is_disabled(),f'Grammar {q["id"]}: locked')
  page.locator('[data-gdtab="edit"]').click();page.locator('[data-gdnote="c0"]').fill(g['correction'][0]['correct']);page.locator('[data-gdedit="0"]').click();ck('Совпадает' in page.locator('#gdEdit0').inner_text(),f'Unit {g["id"]}: correction')
  page.locator('[data-gdtab="transfer"]').click();page.locator('[data-gdnote="draft"]').fill('Initial text');page.locator('[data-gdnote="reason"]').fill('Rule applied');page.locator('[data-gdnote="revision"]').fill('Improved text');page.locator('[data-gdrubric="0"]').select_option('2');page.locator('#gdTransferSave').click();ck('2/8' in page.locator('#gdMsg').inner_text(),f'Unit {g["id"]}: transfer rubric')
 ck(page.locator('#gdLast').inner_text()=='59/60','Grammar current score');ck(page.locator('#gdDue').inner_text()=='1','One wrong due');page.locator('[data-gdtab="review"]').click();q=G[0]['questions'][0];page.locator(f'input[name="gd_{q["id"]}"][value="{q["answer"]}"]').check();page.locator('[data-gdcheck="'+q['id']+'"]').click();ck(page.locator('#gdLast').inner_text()=='60/60','Grammar correction updates current score');ck(page.locator('#gdFirst').inner_text().startswith('98%'),'First attempt score remains distinct');ck(page.locator('#gdDue').inner_text()=='0','Grammar rescheduled')
 page.locator('[data-gdtab="profile"]').click();ck(page.locator('#gdBody .tile').count()==10,'Ten skill profiles');page.locator('#gdImport').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{}'});page.wait_for_timeout(250);ck('отклонён' in page.locator('#gdMsg').inner_text(),'Invalid import rejected');ck(page.locator('#gdLast').inner_text()=='60/60','Invalid import preserves progress')
 # Prior levels and new exam
 for n in ['route','daily','words','unit','sources','foundation','daily2','daily-checkpoint','d2avstudio','city3','d3avstudio','city-checkpoint','people4','d4avstudio','people-checkpoint']:
  page.locator(f'[data-page="{n}"]').click();ck(page.locator('#'+n).is_visible(),'Previous '+n+' opens')
 for n,pre,word in [('foundation','','name'),('daily2','d2_','wake'),('city3','d3_','avenue'),('people4','d4_','neighbour')]:
  page.locator(f'[data-page="{n}"]').click();page.locator('#'+pre+'funit').select_option('1');attr='data-'+pre.rstrip('_')+'ftab' if pre else 'data-ftab';page.locator('['+attr+'="Recall"]').click();page.locator('#'+pre+'fanswer').fill(word);page.locator('#'+pre+'frecall button').click();ck('Верно' in page.locator('#'+pre+'frecallfeedback').inner_text(),'Previous '+n+' recall')
 ck(page.locator('#d5_fknown').inner_text()=='16 / 200','Level 05 independent')
 page.locator('[data-page="grammar-checkpoint"]').click();ck(page.locator('#c5questions fieldset').count()==80,'80 questions');page.locator('#c5grade').click();ck('80' in page.locator('#c5result').inner_text(),'Incomplete exam blocked')
 for q in Q:page.locator(f'input[name="c5q{q["id"]}"][value="{q["answer"]}"]').check()
 page.locator('#c5grade').click();ck('80/80' in page.locator('#c5result').inner_text() and 'Цель достигнута' in page.locator('#c5result').inner_text(),'Exam passed');page.locator('#c5reset').click()
 for q in Q:page.locator(f'input[name="c5q{q["id"]}"][value="{q["answer"] if q["level"]!=1 else (q["answer"]+1)%3}"]').check()
 page.locator('#c5grade').click();ck('70/80' in page.locator('#c5result').inner_text() and 'Нужно повторение' in page.locator('#c5result').inner_text(),'Per-level threshold')
 if mode.startswith('HTTP'):
  page.reload(wait_until='domcontentloaded');ck(page.locator('#d5_fpassed').inner_text()=='1 / 10','Real storage reload');ck(page.locator('#gdLast').inner_text()=='60/60','Grammar real storage reload')
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-page="grammar-deep"]').click();page.locator('[data-gdtab="theory"]').click();ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Mobile no overflow');page.screenshot(path=str(P/'app-mobile.png'));ck(not errs,'No uncaught JS errors: '+str(errs));b.close();srv.shutdown()
rows=list(csv.DictReader(open(P/'Vocabulary-Ledger-1000.csv',encoding='utf-8-sig')));ck(len(rows)==1000 and len({r['word'].casefold() for r in rows})==1000,'1000 distinct lexical entries');ck(len(list((P/'audio').glob('*.mp3')))==220,'220 MP3 files');ck(all((P/'audio'/f'{w["id"]}.mp3').read_bytes()==base64.b64decode(D['clips'][w['id']].split(',')[1]) for u in U for w in u['words']),'Embedded 200 word audio matches files')
files=[('English-International-Level-05-100p.pdf',100),('English-Level-05-Answer-Key-10p.pdf',10),('English-Level-05-AV-Practice-30p.pdf',30),('English-Level-05-AV-Key-10p.pdf',10),('English-Level-05-Grammar-Lab-40p.pdf',40),('English-Level-05-Grammar-Lab-Key-10p.pdf',10),('English-Levels-01-05-Cumulative-Exam-16p.pdf',16),('English-Levels-01-05-Cumulative-Key-8p.pdf',8)]
for f,n in files:
 d=fitz.open(P/f);ck(len(d)==n,f+' count');ck(all(0<=l['bbox'][0] and l['bbox'][2]<=p.rect.width and 0<=l['bbox'][1] and l['bbox'][3]<=p.rect.height for p in d for bl in p.get_text('dict')['blocks'] for l in bl.get('lines',[])),f+' text bounds')
 for i in [0,min(5,n-1),n-1]:d[i].get_pixmap(matrix=fitz.Matrix(1.1,1.1)).save(P/(f[:-4]+f'-{i+1:03}.png'))
(P/'test-results.txt').write_text(f'{len(checks)} checks passed. {mode}. Real microphone and external audio not verified.\n'+'\n'.join('PASS '+c for c in checks)+'\n');print(len(checks),'checks passed;',mode)
