from pathlib import Path
from playwright.sync_api import sync_playwright
import json, fitz
P=Path(__file__).parent; html=(P.parent.parent/'Lingua-Studio-7.3-English.html').read_text(); results=[]
def ck(name,cond):
 assert cond,name
 results.append(name)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage','--autoplay-policy=no-user-gesture-required']);ctx=b.new_context(viewport={'width':1366,'height':900});pg=ctx.new_page();errors=[];pg.on('pageerror',lambda e:errors.append(str(e)))
 pg.evaluate("Object.defineProperty(window,'localStorage',{value:{_data:{},getItem(k){return this._data[k]??null},setItem(k,v){this._data[k]=String(v)},removeItem(k){delete this._data[k]}}})");pg.set_content(html);ck('release opens',pg.locator('h2').first.inner_text().startswith('ENGLISH 1.3'))
 for section in ['home','diagnostic','lesson','typing','hand','dictation','review','writing','roadmap','settings','phon','diag2','recall2','backup2']:
  pg.evaluate(f"go('{section}')");ck('view '+section,pg.locator('h2').count()>0)
 pg.evaluate("go('phon')");pg.screenshot(path=str(P/'app-preview.png'),full_page=True);ck('all 20 level 2 lessons',pg.locator('select option').count()==20)
 pg.evaluate("mode2='finish';render();pass2()");ck('empty lesson cannot pass',not pg.evaluate('!!st2().passed'))
 pg.evaluate("mode2='quiz';render();checkPQuiz()");ck('missing quiz answers blocked','все три' in pg.locator('#pfeedback').inner_text())
 pg.evaluate("lesson2().quiz.forEach(q=>document.getElementsByName(q.id)[(q.options.indexOf(q.a)+1)%3].checked=true);checkPQuiz()")
 ck('wrong answers recorded',pg.evaluate('Object.keys(P.errors).length===3 && !st2().quiz'))
 pg.evaluate("lesson2().quiz.forEach(q=>document.getElementsByName(q.id)[q.options.indexOf(q.a)].checked=true);checkPQuiz()")
 ck('correct quiz',pg.evaluate('st2().quiz'))
 pg.evaluate("mode2='dict';render();playWord2(0)");pg.wait_for_timeout(250);ck('embedded audio decodes',pg.evaluate('playing.readyState>=2 && Number.isFinite(playing.duration) && playing.duration>0'))
 pg.locator('#pdict').fill('wrong');pg.evaluate('dictCheck2()');ck('dictation incorrect',pg.evaluate('st2().dict[0]===false'))
 for i in range(6):
  pg.evaluate(f'dict2={i};render()');pg.locator('#pdict').fill(pg.evaluate('lesson2().words[dict2].en'));pg.evaluate('dictCheck2()')
 ck('six dictation answers',pg.evaluate('Object.values(st2().dict).filter(Boolean).length===6'))
 pg.evaluate("mode2='speak';render()");pg.locator('textarea').fill('A cat sits on a desk.');pg.evaluate("mode2='finish';render()");pg.locator('textarea').fill('Letters and sounds are different.');pg.locator('#pself').check();pg.evaluate('pass2()');ck('lesson completion',pg.evaluate('st2().passed===true'))
 pg.evaluate("go('diag2');diagNext()");ck('diagnostic blocks blank','Выберите' in pg.locator('#pfeedback').inner_text())
 pg.evaluate('P2.diagnostic.forEach(q=>da2[q.id]=q.options.indexOf(q.a));finishDiag2()');ck('seven diagnostic scores',pg.evaluate('P.diagnostic.profile.length===7 && P.diagnostic.profile.every(v=>v.correct===v.total)'))
 pg.evaluate('P.diagnostic=null;skipAudio=true;di2=0;finishDiag2()');ck('skipped audio excluded',pg.evaluate('P.diagnostic.profile.length===6 && P.diagnostic.audioSkipped'))
 pg.evaluate("go('backup2');dl=(name,data,type)=>window.payload=data;exportP()");payload=json.loads(pg.evaluate('window.payload'));ck('combined backup includes both',payload['schema']=='lingua.en.bundle.v1' and payload['phonetics']['lessons']['EN02-01']['passed']);pg.on('dialog',lambda d:d.accept());pg.locator('input[type=file]').set_input_files({'name':'backup.json','mimeType':'application/json','buffer':json.dumps(payload).encode()});pg.wait_for_function("document.getElementById('pfeedback').textContent==='Данные восстановлены.'");ck('bundle import works',pg.evaluate('st2().passed'))
 pg.evaluate('P=newP();P=JSON.parse(localStorage.getItem(K2));render()');ck('new storage restore',pg.evaluate('st2().passed && P.diagnostic.audioSkipped'));ck('separate storage',pg.evaluate("localStorage.getItem(K2)!==null && K2!==KEY"));ck('reject invalid new profile',pg.evaluate("!validP({...P,lessons:{BAD:{}}})"));pg.evaluate("go('recall2')");ck('review schedule saved',pg.evaluate('Object.keys(P.reviews).length>=9'))
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("go('phon');mode2='study';render()");ck('mobile overflow',pg.evaluate('document.documentElement.scrollWidth<=innerWidth'));pg.screenshot(path=str(P/'app-mobile.png'),full_page=True);ck('no JS errors',not errors);b.close()
D=json.loads((P/'level2.json').read_text());ck('20 unique lesson IDs',len(set(l['id'] for l in D['lessons']))==20);ck('60 unique diagnostic IDs',len(set(q['id'] for q in D['diagnostic']))==60);ck('keys valid',all(q['a'] in q['options'] and len(set(q['options']))==3 for q in D['diagnostic']+[q for l in D['lessons'] for q in l['quiz']]));audio=json.loads((P/'audio.json').read_text());ck('all 146 audio assets available',len(audio)==146 and all(w['en'] in audio for l in D['lessons'] for w in l['words']));doc=fitz.open(P/'English-Level-02-100p.pdf');ck('100 PDF pages',len(doc)==100);ck('PDF text bounds',all(b[0]>=35 and b[2]<=page.rect.width-25 and b[1]>=15 and b[3]<=page.rect.height-8 for page in doc for b in page.get_text('blocks')));ck('no replacement characters',all('\ufffd' not in page.get_text() for page in doc));(P/'test-results-1.1.txt').write_text('\n'.join('PASS '+s for s in results)+f'\n{len(results)} checks passed. Chromium set_content, localStorage/download simulated; microphone and actual printer not tested.\n');print(len(results),'PASS')
