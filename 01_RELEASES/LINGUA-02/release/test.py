from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':900});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 html=(Path(__file__).parent/'index.html').read_text().replace('<script id="data"','<script>Object.defineProperty(window,"localStorage",{value:{getItem:k=>window._saved||null,setItem:(k,v)=>window._saved=v}})</script><script id="data"')
 page.set_content(html)
 assert page.evaluate('OBJECTIVES.length===10 && OBJECTIVES.every(x=>x.length===10) && Object.values(BANK).every(x=>x.length===14)')
 for code in ['ru','en','uz','uzc']:
  page.locator('#lang').select_option(code);page.locator('#nav [data-go="diagnosis"]').click();page.locator('#beginDiag').click()
  for i in range(14): page.locator(f'[data-assess="{page.evaluate(f"BANK[S.lang][{i}].a")}"]').click()
  page.locator('#dType').fill(page.evaluate('lang().typing[0]'));page.locator('#dFinish').click();page.locator('#dWrite').fill('Sample');page.locator('#dDone').click();assert page.evaluate('state2().diag.recommend===21 && state2().diag.typing.accuracy===100')
  page.locator('#fromOne').click();assert page.locator('[data-openlevel="2"]').is_disabled();page.locator('[data-openlevel="1"]').first.click();page.locator('#lessonNext').click();page.locator('#lDraft').fill('Sample exercise');page.locator('#toControl').click();q=page.evaluate('lessonData().question.a');page.locator(f'[data-lchoice="{(q+1)%3}"]').click();assert page.locator('#completeLevel').is_disabled();page.locator(f'[data-lchoice="{q}"]').click();page.locator('[data-lcheck]').all()[0].check();assert page.locator('#completeLevel').is_disabled()
  for el in page.locator('[data-lcheck]').all():el.check()
  page.locator('#completeLevel').click();assert page.evaluate('state2().level===2 && state2().done.length===1')
  page.locator('[data-openlevel="2"]').first.click();page.locator('#lessonNext').click();page.locator('#lDraft').fill('Vocabulary sample');page.locator('#toControl').click();page.locator(f'[data-lchoice="{page.evaluate("lessonData().question.a")}"]').click()
  for el in page.locator('[data-lcheck]').all():el.check()
  page.locator('#completeLevel').click();assert page.evaluate('state2().level===3');page.locator('[data-openlevel="3"]').first.click();page.locator('#lessonNext').click();page.locator('#lType').fill(page.evaluate('lessonData().scenario'));page.locator('#lFinish').click();page.locator('#completeLevel').click();assert page.evaluate('state2().level===4')
 assert page.evaluate('Object.values(S.academy2).every(x=>x.level===4 && x.done.length===3)')
 assert page.evaluate('editDistance("abc","axbc")===1 && placement(12)===21 && placement(8)===11 && placement(0)===1')
 page.locator('#nav [data-go="cards"]').click();assert page.locator('#recall').count()==1
 page.locator('#nav [data-go="writing"]').click();assert page.locator('#draft').count()==1
 page.set_viewport_size({'width':390,'height':844});page.evaluate("go('study')");assert page.evaluate('document.documentElement.scrollWidth')<=390
 assert page.evaluate('validBackup(JSON.parse(window._saved))')
 assert not errors, errors
 print('PASS: 4 language variants, diagnostics, placement, three lesson gates per variant, wrong-answer recovery, typing, separate persistence, legacy tools, mobile width, backup format, no JS errors.')
 b.close()
