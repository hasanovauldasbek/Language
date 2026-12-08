from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).resolve().parent.parent
html=(p/'Lingua-Studio-6-Uzbek.html').read_text(); errors=[]
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':960});page.on('pageerror',lambda e:errors.append(str(e)))
 page.evaluate("""()=>{let store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v}})}""")
 page.set_content(html);assert page.locator('[data-level]').count()==20;page.screenshot(path=str(p/'app-desktop.png'))
 page.click('#startdiag');page.click('#diagstart');
 for i in range(40):
  ans=page.evaluate('diag.i<30?DATA.diagnostic[diag.i][script][0]:grammar[diag.i-30][1]')
  if i==0:page.evaluate("document.querySelector('[data-opt]'+(0?'':'')).textContent") # first intentionally wrong
  opts=page.locator('[data-opt]').all();v=[x.inner_text() for x in opts];idx=v.index(ans);opts[1-idx if i==0 else idx].click();page.click('#dn')
 assert page.evaluate('S().diagnostic.spell')==29 and page.evaluate('S().diagnostic.grammar')==10
 page.click('#adopt');page.select_option('#lev','1');page.fill('#draft','Mashq');page.check('#selfcheck');page.click('#complete');assert page.evaluate('progress(1)')==1
 page.select_option('#mode','7');page.fill('#editanswer','hujjat');page.click('#checkedit');assert 'Верно' in page.inner_text('#ef')
 page.click('[data-tab=hand]');page.check('#handdone');page.select_option('#handwhich','right');page.click('#savehand');page.check('#handdone');page.select_option('#handwhich','left');page.click('#savehand');assert page.evaluate('S().hands.length')==2
 page.click('[data-tab=spell]');w=page.evaluate('spell.word');page.click('#hideword');page.fill('#spanswer','ошибка');page.click('#checkword');assert page.evaluate('Object.keys(S().errors).length')>=1
 page.click('[data-tab=review]');answer=page.evaluate('activeReview');page.fill('#reviewanswer',answer);page.click('#checkreview');assert 'Верно' in page.inner_text('#rf')
 page.click('[data-tab=typing]');t=page.evaluate('typingTarget');page.fill('#typed',t);page.click('#finishtype');assert page.evaluate('S().typing[0].acc')==100
 page.click('[data-tab=bridge]');page.fill('#bridgeanswer',page.evaluate('current().d.model'));page.click('#checkbridge');assert 'Совпадает' in page.inner_text('#bf')
 page.click('[data-tab=lex]');page.locator('#lexfile').set_input_files({'name':'sample.tsv','mimeType':'text/plain','buffer':'sinov\tсинов\nyakun\tякун'.encode()});page.wait_for_function('S().imports.length===2');page.fill('#lexq','sinov');page.click('#practicelex');assert page.evaluate('spell.word')=='sinov'
 page.select_option('#script','cyr');assert page.evaluate('S().hands.length')==0;page.click('[data-tab=home]');assert page.locator('[data-level]').count()==20
 page.click('[data-tab=diag]');page.click('#diagstart')
 for i in range(40):
  a=page.evaluate('diag.i<30?DATA.diagnostic[diag.i][script][0]:grammarC[diag.i-30][1]');opts=page.locator('[data-opt]').all();opts[[x.inner_text() for x in opts].index(a)].click();page.click('#dn')
 assert page.evaluate('S().diagnostic.spell')==30 and page.evaluate('S().diagnostic.grammar')==10
 page.click('[data-tab=docs]');page.select_option('#lev','20');page.fill('#docdraft','Таҳлилий ҳисобот.');assert page.evaluate("S().drafts['doc-20-1']")=='Таҳлилий ҳисобот.'
 page.click('[data-tab=lesson]');
 for lv in range(1,21):
  page.select_option('#lev',str(lv));page.select_option('#unit','10');page.select_option('#mode','9');assert page.evaluate('current().page')==100
 page.select_option('#script','lot');assert page.evaluate('S().hands.length')==2
 page.click('[data-tab=backup]');assert page.locator('a[href$="100p.pdf"]').count()==40
 page.click('[data-tab=home]');page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(p/'app-mobile.png'));assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+2')
 assert not errors,errors;print('PASS: both diagnostics, 20-level routing, paper log, both hands, spelling, review, typing, bridge, import, drafts, 40 PDF links, mobile layout, script isolation. Storage simulated. JS errors:',errors)
 b.close()
