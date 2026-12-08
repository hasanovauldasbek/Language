from pathlib import Path
from playwright.sync_api import sync_playwright
p=Path(__file__).parent; s=(p.parent/'Lingua-Studio-5-Russian.html').read_text(); errors=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=browser.new_page(viewport={'width':1440,'height':1000});page.on('pageerror',lambda e:errors.append(str(e)))
 # The execution environment blocks local/HTTP navigation; use document content and a storage mock.
 page.evaluate("""() => {let store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v,removeItem:k=>delete store[k]}})}""");page.set_content(s);print('mock storage')
 assert 'Русская академия' in page.locator('h1').inner_text();assert page.locator('[data-r5level]').count()==12
 assert page.locator('#r5page option').count()==100
 page.screenshot(path=str(p/'app-desktop.png'),full_page=False)
 # Level 1 both hands, word memory, typing.
 for mode in ['right','left']:
  page.click('[data-r5practice='+mode+']');
  for box in page.locator('[data-r5hand]').all():box.check()
  page.click('#r5handSave');assert 'Зачёт' in page.inner_text('#r5result')
 page.click('[data-r5practice=memory]');page.click('#r5hide');assert page.locator('#r5memModels').is_hidden();w=page.evaluate('r5words()')
 for i,v in enumerate(w):page.fill('#r5mem'+str(i),v if i else 'ошибка')
 page.click('#r5memCheck');assert '5/6' in page.inner_text('#r5result')
 page.click('[data-r5utility=errors]');assert 'ошибка' in page.locator('.r5content').inner_text()
 page.click('[data-r5utility=review]');page.click('#r5reviewHide');page.fill('#r5reviewAns',w[0]);page.click('#r5reviewCheck');assert 'Верно' in page.inner_text('#r5result')
 page.click('[data-r5level="1"]');page.click('[data-r5practice=memory]');page.click('#r5hide');
 for i,v in enumerate(w):page.fill('#r5mem'+str(i),v)
 page.click('#r5memCheck');assert '6/6' in page.inner_text('#r5result')
 page.click('[data-r5practice=typing]');t=page.inner_text('#r5target');page.fill('#r5typed','б'+t[1:]);page.click('#r5typeFinish');assert 'зн/мин' in page.inner_text('#r5result')
 page.click('[data-r5utility=keys]');assert page.evaluate('Object.keys(r5state().keys).length')>0;page.click('#r5weakTyping');t=page.inner_text('#r5weakTarget');page.fill('#r5weakInput',t);page.click('#r5weakCheck');assert '100%' in page.inner_text('#r5result')
 page.click('[data-r5level="1"]');page.click('[data-r5practice=typing]');t=page.inner_text('#r5target');page.fill('#r5typed',t);page.click('#r5typeFinish');assert page.evaluate('r5complete(1,1)');page.click('#r5continue');assert page.locator('#r5page').input_value()=='2'
 # Dictation grading without assuming Russian OS voice availability.
 page.click('[data-r5practice=dictation]');word=page.evaluate('r5words()[0]');page.fill('#r5dictAns',word);page.click('#r5dictCheck');assert 'Верно' in page.inner_text('#r5result');page.click('#r5dictNext');assert page.inner_text('#r5dictNum')=='2'
 # Placement, use all correct answers.
 page.click('[data-r5utility=diagnosis]');page.click('#r5diagStart');answers=page.evaluate('R5TEST.map(q=>q[2])');assert len(answers)==20
 for a in answers:page.click(f'[data-r5answer="{a}"]')
 assert page.evaluate('r5state().diag.correct')==20;assert page.evaluate('r5state().diag.recommend')==3
 # Vocabulary import: de-duplicate, preserve order and source, exclude non-Cyrillic.
 page.click('[data-r5utility=vocab]');page.fill('#r5source','Тестовый CSV');page.locator('#r5file').set_input_files({'name':'sample.csv','mimeType':'text/csv','buffer':'rank;lemma\n1;дом\n2;работа\n3;дом\n4;test\n5;система'.encode()});page.wait_for_function("r5state().imported.length===3");assert page.evaluate('r5state().imported')==['дом','работа','система'];page.fill('#r5search','работа');assert 'работа' in page.inner_text('#r5vocabList');page.click('#r5wordPractice');page.click('#r5vhide');page.fill('#r5v0','работа');page.click('#r5vcheck');assert '1/1' in page.inner_text('#r5result')
 # All levels open and lesson list intact. Level 12 drafting and self-review.
 for lv in range(1,13):page.click(f'[data-r5level="{lv}"]');page.select_option('#r5page','100');assert page.locator('#r5page option').count()==100
 page.click('[data-r5practice=write]');page.fill('#r5draft','Учебная аналитическая работа.');
 for box in page.locator('[data-r5write]').all():box.check()
 page.click('#r5writeSave');assert page.evaluate('r5complete(12,100)');page.click('[data-r5practice=lesson]');page.click('[data-r5practice=write]');assert 'Учебная' in page.locator('#r5draft').input_value()
 # Persistence and previous modules.
 page.evaluate('S=JSON.parse(localStorage.getItem(KEY));go("russian5")');assert page.evaluate('r5complete(12,100)');assert page.evaluate('r5state().imported.length')==3
 for route in ['home','writing4','quiz','cards','typing','writing','history','academy','settings']:
  page.evaluate('(v)=>go(v)',route);print('route',route,page.locator('h1').count());assert page.locator('#app').inner_text().strip()
 page.evaluate('go("russian5")');page.set_viewport_size({'width':390,'height':844});page.click('[data-r5level="1"]');page.screenshot(path=str(p/'app-mobile.png'),full_page=True);assert page.evaluate('document.documentElement.scrollWidth<=window.innerWidth+2')
 print('All scenarios passed; JS errors:',errors);assert not errors
 browser.close()
