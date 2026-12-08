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
  page.goto(f'http://127.0.0.1:{srv.server_port}/English-International-2.3-People.html',wait_until='domcontentloaded',timeout=5000)
  if not page.locator('#d4_funit').count():raise RuntimeError('blocked')
 except Exception:
  mode='Chromium set_content with emulated localStorage';page=b.new_page(viewport={'width':1280,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.evaluate("""()=>{let s={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>s[k]??null,setItem:(k,v)=>s[k]=String(v),removeItem:k=>delete s[k]}})}""");page.set_content((P/'English-International-2.3-People.html').read_text(),wait_until='domcontentloaded')
 page.set_default_timeout(5000)
 ck(not errs,'No startup JS errors: '+str(errs));ck(page.locator('#people4').is_visible(),'Level 04 opens by default');ck(page.locator('#d4_funit option').count()==10,'10 Level 04 units');ck(page.evaluate('()=>{let a=[...document.querySelectorAll("[id]")].map(x=>x.id);return new Set(a).size===a.length}'),'No duplicate DOM IDs');page.screenshot(path=str(P/'app-preview.png'))
 for u in U:
  page.locator('#d4_funit').select_option(str(u['id']));page.locator('[data-d4ftab="Learn"]').click();ck(page.locator('#d4_fcontent .tile').count()==20,f'Unit {u["id"]}: 20 word cards')
  for tab,k,qs in [('Reading','r',u['rq']),('Listening','l',u['lq']),('Grammar','g',u['gq'])]:
   page.locator(f'[data-d4ftab="{tab}"]').click()
   for i,(_,a) in enumerate(qs):page.locator(f'[data-d4answer="{k}{i}"]').fill(a)
   page.locator('#d4_fcheck').click();ck(page.locator('#d4_fmsg').inner_text().startswith(f'{len(qs)}/{len(qs)}'),f'Unit {u["id"]}: {tab} scoring')
  page.locator('[data-d4ftab="Writing"]').click();page.locator('#d4_fdraft').fill('First attempt.');page.locator('#d4_frevision').fill(u['model']);page.locator('#d4_fexplain').fill('My explanation.');page.locator('[data-d4ftab="Speaking"]').click();page.locator('#d4_fspoken').check();page.locator('[data-d4ftab="Mastery"]').click();ck(page.locator('#d4_fpass').is_disabled(),f'Unit {u["id"]}: incomplete mastery blocked')
 page.locator('#d4_funit').select_option('1');page.locator('[data-d4ftab="Recall"]').click()
 for w in U[0]['words'][:16]:
  page.locator('#d4_fanswer').fill('neighbor' if w['en']=='neighbour' else w['en']);page.locator('#d4_frecall button').click();ck('Верно' in page.locator('#d4_frecallfeedback').inner_text(),f'Recall: {w["en"]}');page.locator('#d4_fnext').click()
 page.locator('[data-d4ftab="Mastery"]').click();ck(page.locator('#d4_fpass').is_enabled(),'Completed mastery unlocks');page.locator('#d4_fpass').click();ck(page.locator('#d4_fpassed').inner_text()=='1 / 10','Mastery saved')
 page.locator('[data-page="d4avstudio"]').click();ck(page.locator('#d4avstudio').is_visible(),'AV Level 04 opens')
 for u in U:
  page.locator('#d4avunit').select_option(str(u['id']));ck(page.locator('#d4avtrans').is_hidden(),f'AV {u["id"]}: transcript hidden')
  for i,(_,a) in enumerate(u['questions']):page.locator('#d4avq'+str(i)).fill(a)
  page.locator('#d4avcheck').click();ck(page.locator('#d4avmsg').inner_text().startswith('3/3'),f'AV {u["id"]}: listening score')
 ck(page.locator('#d4avL').inner_text()=='10/10','AV stats')
 ck(page.locator('#d4avplayer').evaluate('async a=>{a.load();if(a.readyState>=1)return a.duration>0;return await new Promise(r=>{a.onloadedmetadata=()=>r(a.duration>0);a.onerror=()=>r(false);setTimeout(()=>r(false),4000)})}'),'Dialogue MP3 decoded')
 page.locator('#d4avplayerrate').select_option('0.75');ck(page.locator('#d4avplayer').evaluate('(a)=>a.playbackRate')==.75,'Playback rate')
 page.locator('#d4avunit').select_option('1');page.locator('[data-d4av="spell"]').click();page.locator('#d4avspellinput').fill('neigbor');page.locator('#d4avspellform button').click();ck('Исправьте' in page.locator('#d4avspellresult').inner_text(),'Wrong spelling marked')
 page.locator('[data-d4av="review"]').click();page.locator('#d4avspellinput').fill('neighbor');page.locator('#d4avspellform button').click();ck('Верно' in page.locator('#d4avspellresult').inner_text(),'Spelling review correct');ck(page.locator('#d4avW').inner_text()=='1/200','Spelling stats');page.locator('#d4avnext').click();ck('Нет слов' in page.locator('#d4avcontent').inner_text(),'Review rescheduled')
 page.locator('[data-d4av="speak"]').click();page.locator('#d4avdraft').fill('My cousin is visiting.');page.locator('#d4avself').check();page.locator('#d4avsavespeak').click();ck(page.locator('#d4avS').inner_text()=='1/10','Speaking self-assessment saved');page.locator('#d4avunit').select_option('2');page.locator('#d4avunit').select_option('1');ck(page.locator('#d4avdraft').input_value()=='My cousin is visiting.','Speaking draft restored')
 page.locator('[data-d4av="library"]').click();page.locator('#d4avfile').set_input_files(str(P/'audio/dialogue-01.mp3'));ck(page.locator('#d4avlocal').get_attribute('src').startswith('blob:'),'User audio import')
 page.locator('[data-d4av="settings"]').click();good={'schema':'lingua.en.people.av.v23','unit':2,'listen':{'1':3},'speech':{},'spell':{}};page.locator('#d4avrestore').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(good).encode()});page.wait_for_timeout(250);ck(page.locator('#d4avunit').input_value()=='2','Level 04 AV backup restored')
 page.locator('#d4avrestore').set_input_files({'name':'wrong.json','mimeType':'application/json','buffer':b'{}'});page.wait_for_timeout(250);ck('отклонён' in page.locator('#d4avmsg').inner_text(),'Malformed backup rejected')
 for n in ['route','daily','words','unit','sources','foundation','daily2','daily-checkpoint','d2avstudio','city3','d3avstudio','city-checkpoint']:
  page.locator(f'[data-page="{n}"]').click();ck(page.locator('#'+n).is_visible(),'Previous '+n+' opens')
 page.locator('[data-page="foundation"]').click();page.locator('#funit').select_option('1');page.locator('[data-ftab="Recall"]').click();page.locator('#fanswer').fill('name');page.locator('#frecall button').click();ck('Верно' in page.locator('#frecallfeedback').inner_text(),'Level 01 recall still works');ck(page.locator('#fknown').inner_text()=='1 / 200','Level 01 independent stats')
 page.locator('[data-page="daily2"]').click();page.locator('#d2_funit').select_option('1');page.locator('[data-d2ftab="Recall"]').click();page.locator('#d2_fanswer').fill('wake');page.locator('#d2_frecall button').click();ck('Верно' in page.locator('#d2_frecallfeedback').inner_text(),'Level 02 recall still works');ck(page.locator('#d2_fknown').inner_text()=='1 / 200','Level 02 independent stats');ck(page.locator('#d4_fknown').inner_text()=='16 / 200','Level 04 stats unchanged')
 page.locator('[data-page="city3"]').click();page.locator('#d3_funit').select_option('1');page.locator('[data-d3ftab="Recall"]').click();page.locator('#d3_fanswer').fill('avenue');page.locator('#d3_frecall button').click();ck('Верно' in page.locator('#d3_frecallfeedback').inner_text(),'Level 03 recall still works');ck(page.locator('#d4_fknown').inner_text()=='16 / 200','Level 04 independent stats')
 if mode=='HTTP localhost':
  page.reload(wait_until='domcontentloaded');ck(page.locator('#d4_fpassed').inner_text()=='1 / 10','Real storage survives reload')
 page.locator('[data-page="people-checkpoint"]').click();ck(page.locator('#c4questions fieldset').count()==60,'60 cumulative questions');page.locator('#c4grade').click();ck('60' in page.locator('#c4result').inner_text(),'Incomplete exam blocked')
 for q in Q:page.locator(f'input[name="c4q{q["id"]}"][value="{q["answer"]}"]').check()
 page.locator('#c4grade').click();ck('60/60' in page.locator('#c4result').inner_text(),'Cumulative exam full score');ck('Цель достигнута' in page.locator('#c4result').inner_text(),'All four thresholds passed');ck(page.locator('#c4grade').is_disabled(),'Submission locks answers');page.locator('#c4reset').click();ck(page.locator('#c4grade').is_enabled(),'Reset works')
 for q in Q:page.locator(f'input[name="c4q{q["id"]}"][value="{q["answer"] if q["level"]!=1 else (q["answer"]+1)%3}"]').check()
 page.locator('#c4grade').click();ck('50/60' in page.locator('#c4result').inner_text() and 'Уровень 1: 0/10' in page.locator('#c4result').inner_text() and 'Нужно повторение' in page.locator('#c4result').inner_text(),'Per-level threshold and remediation')
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-page="people4"]').click();page.locator('[data-d4ftab="Learn"]').click();ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Mobile no horizontal overflow');page.screenshot(path=str(P/'app-mobile.png'));ck(not errs,'No uncaught JS errors');b.close();srv.shutdown()
with zipfile.ZipFile(R/'LINGUA-STUDIO-MASTER-1.9.zip') as z:
 old=set()
 for base in ['Foundation-Vocabulary-200.csv','Daily-Life-Vocabulary-200.csv','City-Vocabulary-200.csv']:
  n=next(n for n in z.namelist() if n.endswith('/'+base));old.update(r['word'].casefold() for r in csv.DictReader(z.read(n).decode('utf-8-sig').splitlines()))
new=[w['en'].casefold() for u in U for w in u['words']];ck(len(set(new))==200 and not old.intersection(new),'200 unique new entries; no previous 600 entries overlap');ck(len(list((P/'audio').glob('*.mp3')))==220,'220 new MP3 files');ck(all((P/'audio'/f'{w["id"]}.mp3').read_bytes()==base64.b64decode(D['clips'][w['id']].split(',')[1]) for u in U for w in u['words']),'All 200 word clips match embedded bytes')
for f,n in [('English-International-Level-04-100p.pdf',100),('English-Level-04-Answer-Key-10p.pdf',10),('English-Level-04-AV-Practice-30p.pdf',30),('English-Level-04-AV-Key-10p.pdf',10),('English-Levels-01-04-Cumulative-Exam-12p.pdf',12),('English-Levels-01-04-Cumulative-Key-6p.pdf',6)]:
 d=fitz.open(P/f);ck(len(d)==n,f+' page count');ck(all(0<=l['bbox'][0] and l['bbox'][2]<=p.rect.width and 0<=l['bbox'][1] and l['bbox'][3]<=p.rect.height for p in d for b in p.get_text('dict')['blocks'] for l in b.get('lines',[])),f+' text bounds')
(P/'test-results.txt').write_text(f'{len(checks)} checks passed. {mode}. Real microphone and external audio not verified.\n'+'\n'.join('PASS '+c for c in checks)+'\n');print(len(checks),'checks passed;',mode)
