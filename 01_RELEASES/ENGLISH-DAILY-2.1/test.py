from pathlib import Path
import json,fitz,base64,csv,zipfile,hashlib,re
from playwright.sync_api import sync_playwright
P=Path(__file__).parent;R=P.parent;D=json.loads((P/'av-data.json').read_text());U=D['units'];checks=[]
def ck(v,m):
 assert v,m;checks.append(m)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--use-fake-device-for-media-stream','--use-fake-ui-for-media-stream']);page=b.new_page(viewport={'width':1280,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)))
 # Test real localhost first, fallback to browser set_content with a storage shim if blocked.
 import threading,http.server,functools
 srv=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(P)));threading.Thread(target=srv.serve_forever,daemon=True).start();mode='real HTTP localhost'
 try:
  page.goto(f'http://127.0.0.1:{srv.server_port}/English-International-2.1-Daily-Life.html',wait_until='domcontentloaded',timeout=4000)
  if not page.locator('#d2_funit').count():raise RuntimeError('blocked')
 except Exception:
  mode='Chromium set_content with emulated localStorage';page=b.new_page(viewport={'width':1280,'height':900});errs=[];page.on('pageerror',lambda e:errs.append(str(e)));page.evaluate("""()=>{let s={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>s[k]??null,setItem:(k,v)=>s[k]=String(v),removeItem:k=>delete s[k]}})}""");page.set_content((P/'English-International-2.1-Daily-Life.html').read_text(),wait_until='domcontentloaded')
 ck(not errs,'No errors at startup');ck(page.locator('#daily2').is_visible(),'Level 02 opens by default');ck(page.locator('#d2_funit option').count()==10,'10 Level 02 units');ck(page.evaluate('()=>{let a=[...document.querySelectorAll("[id]")].map(x=>x.id);return new Set(a).size===a.length}'),'No duplicate DOM IDs')
 page.screenshot(path=str(P/'app-preview.png'))
 for u in U:
  page.locator('#d2_funit').select_option(str(u['id']));ck(page.locator('#d2_fcontent .tile').count()==20,f'Unit {u["id"]} 20 vocabulary cards')
  for tab,k,qs in [('Reading','r',u['rq']),('Listening','l',u['lq']),('Grammar','g',u['gq'])]:
   page.locator(f'[data-d2ftab="{tab}"]').click()
   for i,(_,a) in enumerate(qs):page.locator(f'[data-d2answer="{k}{i}"]').fill(a)
   page.locator('#d2_fcheck').click();ck(page.locator('#d2_fmsg').inner_text().startswith(f'{len(qs)}/{len(qs)}'),f'Unit {u["id"]} {tab} scoring')
  page.locator('[data-d2ftab="Writing"]').click();page.locator('#d2_fdraft').fill('First attempt.');page.locator('#d2_frevision').fill(u['model']);page.locator('#d2_fexplain').fill('My explanation.');page.locator('[data-d2ftab="Speaking"]').click();page.locator('#d2_fspoken').check();page.locator('[data-d2ftab="Mastery"]').click();ck(page.locator('#d2_fpass').is_disabled(),f'Unit {u["id"]} incomplete mastery blocked')
 page.locator('#d2_funit').select_option('1');page.locator('[data-d2ftab="Recall"]').click()
 for w in U[0]['words'][:16]:
  page.locator('#d2_fanswer').fill(w['en']);page.locator('#d2_frecall button').click();ck('Верно' in page.locator('#d2_frecallfeedback').inner_text(),f'Recall {w["en"]}');page.locator('#d2_fnext').click()
 page.locator('[data-d2ftab="Mastery"]').click();ck(page.locator('#d2_fpass').is_enabled(),'Completed mastery unlocks');page.locator('#d2_fpass').click();ck(page.locator('#d2_fpassed').inner_text()=='1 / 10','Mastery saved')
 page.locator('[data-page="d2avstudio"]').click();ck(page.locator('#d2avstudio').is_visible(),'Level 02 AV opens')
 for u in U:
  page.locator('#d2avunit').select_option(str(u['id']));ck(page.locator('#d2avtrans').is_hidden(),f'AV {u["id"]} hides transcript')
  for i,(_,a) in enumerate(u['questions']):page.locator('#d2avq'+str(i)).fill(a)
  page.locator('#d2avcheck').click();ck(page.locator('#d2avmsg').inner_text().startswith('3/3'),f'AV {u["id"]} listening score')
 ck(page.locator('#d2avL').inner_text()=='10/10','AV stats')
 ck(page.locator('#d2avplayer').evaluate('async a=>{a.load();if(a.readyState>=1)return a.duration>0;return await new Promise(r=>{a.onloadedmetadata=()=>r(a.duration>0);a.onerror=()=>r(false);setTimeout(()=>r(false),4000)})}'),'Dialogue MP3 decodes in Chromium')
 page.locator('#d2avplayerrate').select_option('0.75');ck(page.locator('#d2avplayer').evaluate('(a)=>a.playbackRate')==.75,'Speed control')
 page.locator('#d2avunit').select_option('1');page.locator('[data-d2av="spell"]').click();page.locator('#d2avspellinput').fill('wack');page.locator('#d2avspellform button').click();ck('Исправьте' in page.locator('#d2avspellresult').inner_text(),'Wrong spelling marked')
 page.locator('[data-d2av="review"]').click();page.locator('#d2avspellinput').fill('wake');page.locator('#d2avspellform button').click();ck('Верно' in page.locator('#d2avspellresult').inner_text(),'Spelling review correct');ck(page.locator('#d2avW').inner_text()=='1/200','Spelling stats');page.locator('#d2avnext').click();ck('Нет слов' in page.locator('#d2avcontent').inner_text(),'Review rescheduled')
 page.locator('[data-d2av="speak"]').click();page.locator('#d2avdraft').fill('I wake at six.');page.locator('#d2avself').check();page.locator('#d2avsavespeak').click();ck(page.locator('#d2avS').inner_text()=='1/10','Speaking self-assessment saved');page.locator('#d2avunit').select_option('2');page.locator('#d2avunit').select_option('1');ck(page.locator('#d2avdraft').input_value()=='I wake at six.','Speaking draft restored')
 page.locator('[data-d2av="library"]').click();page.locator('#d2avfile').set_input_files(str(P/'audio/dialogue-01.mp3'));ck(page.locator('#d2avlocal').get_attribute('src').startswith('blob:'),'User audio file import')
 page.locator('[data-d2av="settings"]').click();good={'schema':'lingua.en.daily.av.v21','unit':2,'listen':{'1':3},'speech':{},'spell':{}};page.locator('#d2avrestore').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(good).encode()});page.wait_for_timeout(250);ck(page.locator('#d2avunit').input_value()=='2','Level 02 AV backup restored')
 page.locator('#d2avrestore').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':b'{}'});page.wait_for_timeout(250);ck('отклонён' in page.locator('#d2avmsg').inner_text(),'Malformed backup rejected')
 for n in ['route','daily','words','unit','sources','foundation']:
  page.locator(f'[data-page="{n}"]').click();ck(page.locator('#'+n).is_visible(),'Previous '+n+' opens')
 page.locator('#funit').select_option('1');page.locator('[data-ftab="Recall"]').click();page.locator('#fanswer').fill('name');page.locator('#frecall button').click();ck('Верно' in page.locator('#frecallfeedback').inner_text(),'Level 01 recall still works');ck(page.locator('#fknown').inner_text()=='1 / 200','Level 01 independent statistics')
 ck(page.locator('#d2_fknown').inner_text()=='16 / 200','Level 02 stats unchanged')
 page.locator('[data-av="listen"]').click();ck(page.locator('#avplayer').count()==1,'Previous AV panel works')
 if mode=='real HTTP localhost':
  page.reload(wait_until='domcontentloaded');ck(page.locator('#d2_fpassed').inner_text()=='1 / 10','Real storage survives page reload')
 page.locator('[data-page="daily-checkpoint"]').click();ck(page.locator('#dcquestions fieldset').count()==20,'20 independent final questions');page.locator('#dcgrade').click();ck('Осталось 20' in page.locator('#dcresult').inner_text(),'Incomplete checkpoint blocked');Q=json.loads((P/'checkpoint.json').read_text());
 for q in Q:page.locator(f'input[name="dc{q["id"]}"][value="{q["answer"]}"]').check()
 page.locator('#dcgrade').click();ck('20/20' in page.locator('#dcresult').inner_text(),'Checkpoint full score');ck(page.locator('#dcgrade').is_disabled(),'Checkpoint locked after submission');page.locator('#dcreset').click();ck(page.locator('#dcgrade').is_enabled(),'Checkpoint reset');
 for q in Q:page.locator(f'input[name="dc{q["id"]}"][value="{(q["answer"]+1)%3}"]').check()
 page.locator('#dcgrade').click();ck('0/20' in page.locator('#dcresult').inner_text(),'Incorrect checkpoint graded correctly');ck('Повторите урок' in page.locator('#dcresult').inner_text(),'Checkpoint remediation suggestions');
 page.set_viewport_size({'width':390,'height':844});page.locator('[data-page="daily2"]').click();page.locator('[data-d2ftab="Learn"]').click();ck(page.evaluate('document.documentElement.scrollWidth<=innerWidth'),'Mobile viewport no overflow');page.screenshot(path=str(P/'app-mobile.png'));ck(not errs,'No uncaught JS errors');b.close();srv.shutdown()
old={r['word'].casefold() for r in csv.DictReader(open(R/'english20/Foundation-Vocabulary-200.csv',encoding='utf-8-sig'))};new=[w['en'].casefold() for u in U for w in u['words']];ck(len(set(new))==200 and not old.intersection(new),'200 unique new words; no Level 01 overlap');ck(len(list((P/'audio').glob('*.mp3')))==220,'220 new MP3 files');ck(all((P/'audio'/f'{w["id"]}.mp3').read_bytes()==base64.b64decode(D['clips'][w['id']].split(',')[1]) for u in U for w in u['words']),'All 200 embedded word clips match files')
for f,n in [('English-International-Level-02-100p.pdf',100),('English-Level-02-Answer-Key-10p.pdf',10),('English-Level-02-AV-Practice-30p.pdf',30),('English-Level-02-AV-Key-10p.pdf',10),('English-Level-02-Checkpoint-4p.pdf',4),('English-Level-02-Checkpoint-Key-2p.pdf',2)]:
 d=fitz.open(P/f);ck(len(d)==n,f+' page count');ck(all(0<=l['bbox'][0] and l['bbox'][2]<=p.rect.width and 0<=l['bbox'][1] and l['bbox'][3]<=p.rect.height for p in d for b in p.get_text('dict')['blocks'] for l in b.get('lines',[])),f+' text bounds')
(P/'test-results.txt').write_text(f'{len(checks)} checks passed. {mode}. Real microphone and online audio not verified.\n'+'\n'.join('PASS '+c for c in checks)+'\n');print(len(checks),'checks passed;',mode)
