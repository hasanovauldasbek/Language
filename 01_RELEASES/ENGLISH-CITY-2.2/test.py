from pathlib import Path
import json,fitz,base64,csv,zipfile,hashlib,re,threading,http.server,functools
from playwright.sync_api import sync_playwright
P=Path(__file__).parent; R=P.parent; D=json.loads((P/'av-data.json').read_text());U=D['units'];Q=json.loads((P/'checkpoint.json').read_text());checks=[]
def ck(v,m):
 assert v,m;checks.append(m)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']); page=b.new_page(viewport={'width':1280,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(P)));threading.Thread(target=srv.serve_forever,daemon=True).start();mode='HTTP localhost'
 try:
  page.goto(f'http://127.0.0.1:{srv.server_port}/English-International-2.2-City.html',wait_until='domcontentloaded',timeout=5000)
  if not page.locator('#d3_funit').count():raise RuntimeError('blocked')
 except Exception:
  mode='Chromium set_content with emulated localStorage';page=b.new_page(viewport={'width':1280,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.evaluate("""()=>{let s={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>s[k]??null,setItem:(k,v)=>s[k]=String(v),removeItem:k=>delete s[k]}})}""");page.set_content((P/'English-International-2.2-City.html').read_text(),wait_until='domcontentloaded')
 page.set_default_timeout(5000)
 ck(not errs,'No startup JS errors: '+str(errs));ck(page.locator('#city3').is_visible(),'Level 03 opens by default');ck(page.locator('#d3_funit option').count()==10,'10 Level 03 units');ck(page.evaluate('()=>{let a=[...document.querySelectorAll("[id]")].map(x=>x.id);return new Set(a).size===a.length}'),'No duplicate DOM IDs');page.screenshot(path=str(P/'app-preview.png'))
 for u in U:
  page.locator('#d3_funit').select_option(str(u['id']));page.locator('[data-d3ftab="Learn"]').click();ck(page.locator('#d3_fcontent .tile').count()==20,f'Unit {u["id"]}: 20 word cards')
  for tab,k,qs in [('Reading','r',u['rq']),('Listening','l',u['lq']),('Grammar','g',u['gq'])]:
   page.locator(f'[data-d3ftab="{tab}"]').click()
   for i,(_,a) in enumerate(qs):page.locator(f'[data-d3answer="{k}{i}"]').fill(a)
   page.locator('#d3_fcheck').click();ck(page.locator('#d3_fmsg').inner_text().startswith(f'{len(qs)}/{len(qs)}'),f'Unit {u["id"]}: {tab} scoring')
  page.locator('[data-d3ftab="Writing"]').click();page.locator('#d3_fdraft').fill('First attempt.');page.locator('#d3_frevision').fill(u['model']);page.locator('#d3_fexplain').fill('My explanation.');page.locator('[data-d3ftab="Speaking"]').click();page.locator('#d3_fspoken').check();page.locator('[data-d3ftab="Mastery"]').click();ck(page.locator('#d3_fpass').is_disabled(),f'Unit {u["id"]}: incomplete mastery blocked')
 page.locator('#d3_funit').select_option('1');page.locator('[data-d3ftab="Recall"]').click()
 for w in U[0]['words'][:16]:
  page.locator('#d3_fanswer').fill(w['en']);page.locator('#d3_frecall button').click();ck('Верно' in page.locator('#d3_frecallfeedback').inner_text(),f'Recall: {w["en"]}');page.locator('#d3_fnext').click()
 page.locator('[data-d3ftab="Mastery"]').click();ck(page.locator('#d3_fpass').is_enabled(),'Completed mastery unlocks');page.locator('#d3_fpass').click();ck(page.locator('#d3_fpassed').inner_text()=='1 / 10','Mastery saved')
 page.locator('[data-page="d3avstudio"]').click();ck(page.locator('#d3avstudio').is_visible(),'AV Level 03 opens')
 for u in U:
  page.locator('#d3avunit').select_option(str(u['id']));ck(page.locator('#d3avtrans').is_hidden(),f'AV {u["id"]}: transcript hidden')
  for i,(_,a) in enumerate(u['questions']):page.locator('#d3avq'+str(i)).fill(a)
  page.locator('#d3avcheck').click();ck(page.locator('#d3avmsg').inner_text().startswith('3/3'),f'AV {u["id"]}: listening score')
 ck(page.locator('#d3avL').inner_text()=='10/10','AV stats')
 ck(page.locator('#d3avplayer').evaluate('async a=>{a.load();if(a.readyState>=1)return a.duration>0;return await new Promise(r=>{a.onloadedmetadata=()=>r(a.duration>0);a.onerror=()=>r(false);setTimeout(()=>r(false),4000)})}'),'Dialogue MP3 decoded')
 page.locator('#d3avplayerrate').select_option('0.75');ck(page.locator('#d3avplayer').evaluate('(a)=>a.playbackRate')==.75,'Playback rate')
 page.locator('#d3avunit').select_option('1');page.locator('[data-d3av="spell"]').click();page.locator('#d3avspellinput').fill('avenu');page.locator('#d3avspellform button').click();ck('Исправьте' in page.locator('#d3avspellresult').inner_text(),'Wrong spelling marked')
 page.locator('[data-d3av="review"]').click();page.locator('#d3avspellinput').fill('avenue');page.locator('#d3avspellform button').click();ck('Верно' in page.locator('#d3avspellresult').inner_text(),'Spelling review correct');ck(page.locator('#d3avW').inner_text()=='1/200','Spelling stats');page.locator('#d3avnext').click();ck('Нет слов' in page.locator('#d3avcontent').inner_text(),'Review rescheduled')
 page.locator('[data-d3av="speak"]').click();page.locator('#d3avdraft').fill('Cross the bridge.');page.locator('#d3avself').check();page.locator('#d3avsavespeak').click();ck(page.locator('#d3avS').inner_text()=='1/10','Speaking self-assessment saved');page.locator('#d3avunit').select_option('2');page.locator('#d3avunit').select_option('1');ck(page.locator('#d3avdraft').input_value()=='Cross the bridge.','Speaking draft restored')
 page.locator('[data-d3av="library"]').click();page.locator('#d3avfile').set_input_files(str(P/'audio/dialogue-01.mp3'));ck(page.locator('#d3avlocal').get_attribute('src').startswith('blob:'),'User audio import')
 page.locator('[data-d3av="settings"]').click();good={'schema':'lingua.en.city.av.v22','unit':2,'listen':{'1':3},'speech':{},'spell':{}};page.locator('#d3avrestore').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(good).encode()});page.wait_for_timeout(250);ck(page.locator('#d3avunit').input_value()=='2','Level 03 AV backup restored')
 page.locator('#d3avrestore').set_input_files({'name':'wrong.json','mimeType':'application/json','buffer':b'{}'});page.wait_for_timeout(250);ck('отклонён' in page.locator('#d3avmsg').inner_text(),'Malformed backup rejected')
 for n in ['route','daily','words','unit','sources','foundation','daily2','daily-checkpoint','d2avstudio']:
  page.locator(f'[data-page="{n}"]').click();ck(page.locator('#'+n).is_visible(),'Previous '+n+' opens')
 page.locator('[data-page="foundation"]').click();page.locator('#funit').select_option('1');page.locator('[data-ftab="Recall"]').click();page.locator('#fanswer').fill('name');page.locator('#frecall button').click();ck('Верно' in page.locator('#frecallfeedback').inner_text(),'Level 01 recall still works');ck(page.locator('#fknown').inner_text()=='1 / 200','Level 01 independent stats')
 page.locator('[data-page="daily2"]').click();page.locator('#d2_funit').select_option('1');page.locator('[data-d2ftab="Recall"]').click();page.locator('#d2_fanswer').fill('wake');page.locator('#d2_frecall button').click();ck('Верно' in page.locator('#d2_frecallfeedback').inner_text(),'Level 02 recall still works');ck(page.locator('#d2_fknown').inner_text()=='1 / 200','Level 02 independent stats');ck(page.locator('#d3_fknown').inner_text()=='16 / 200','Level 03 stats unchanged')
 if mode=='HTTP localhost':
  page.reload(wait_until='domcontentloaded');ck(page.locator('#d3_fpassed').inner_text()=='1 / 10','Real storage survives reload')
 page.locator('[data-page="city-checkpoint"]').click();ck(page.locator('#c3questions fieldset').count()==40,'40 independent cumulative questions');page.locator('#c3grade').click();ck('40' in page.locator('#c3result').inner_text(),'Incomplete exam blocked')
 for q in Q:page.locator(f'input[name="c3q{q["id"]}"][value="{q["answer"]}"]').check()
 page.locator('#c3grade').click();ck('40/40' in page.locator('#c3result').inner_text(),'Cumulative exam full score');ck('Цель достигнута' in page.locator('#c3result').inner_text(),'All three thresholds passed');ck(page.locator('#c3grade').is_disabled(),'Submission locks answers');page.locator('#c3reset').click();ck(page.locator('#c3grade').is_enabled(),'Reset works')
 for q in Q:page.locator(f'input[name="c3q{q["id"]}"][value="{q["answer"] if q["level"]!=1 else (q["answer"]+1)%3}"]').check()
 page.locator('#c3grade').click();ck('30/40' in page.locator('#c3result').inner_text() and 'Уровень 1: 0/10' in page.locator('#c3result').inner_text() and 'Нужно повторение' in page.locator('#c3result').inner_text(),'Per-level threshold and remediation')
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-page="city3"]').click();page.locator('[data-d3ftab="Learn"]').click();ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Mobile no horizontal overflow');page.screenshot(path=str(P/'app-mobile.png'));ck(not errs,'No uncaught JS errors');b.close();srv.shutdown()
with zipfile.ZipFile(R/'ENGLISH-2.1-Daily-Life-complete.zip') as z:
 old={r['word'].casefold() for f in ['english20/Foundation-Vocabulary-200.csv','english21/Daily-Life-Vocabulary-200.csv'] for r in csv.DictReader(z.read(f).decode('utf-8-sig').splitlines())}
new=[w['en'].casefold() for u in U for w in u['words']];ck(len(set(new))==200 and not old.intersection(new),'200 unique new entries; no previous 400 entries overlap');ck(len(list((P/'audio').glob('*.mp3')))==220,'220 new MP3 files');ck(all((P/'audio'/f'{w["id"]}.mp3').read_bytes()==base64.b64decode(D['clips'][w['id']].split(',')[1]) for u in U for w in u['words']),'All 200 word clips match embedded bytes')
for f,n in [('English-International-Level-03-100p.pdf',100),('English-Level-03-Answer-Key-10p.pdf',10),('English-Level-03-AV-Practice-30p.pdf',30),('English-Level-03-AV-Key-10p.pdf',10),('English-Levels-01-03-Cumulative-Exam-8p.pdf',8),('English-Levels-01-03-Cumulative-Key-4p.pdf',4)]:
 d=fitz.open(P/f);ck(len(d)==n,f+' page count');ck(all(0<=l['bbox'][0] and l['bbox'][2]<=p.rect.width and 0<=l['bbox'][1] and l['bbox'][3]<=p.rect.height for p in d for b in p.get_text('dict')['blocks'] for l in b.get('lines',[])),f+' text bounds')
(P/'test-results.txt').write_text(f'{len(checks)} checks passed. {mode}. Real microphone and external audio not verified.\n'+'\n'.join('PASS '+c for c in checks)+'\n');print(len(checks),'checks passed;',mode)
