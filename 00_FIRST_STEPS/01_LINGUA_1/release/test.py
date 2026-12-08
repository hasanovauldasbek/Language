"""Browser smoke test with in-memory storage (file:// navigation blocked in build environment)."""
from playwright.sync_api import sync_playwright
from pathlib import Path
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=b.new_page(viewport={'width':1440,'height':900});errors=[]
 page.on('pageerror',lambda e:errors.append(str(e)))
 html=(Path(__file__).parent/'index.html').read_text().replace('<script id="data"','<script>Object.defineProperty(window,"localStorage",{value:{getItem:k=>window._saved||null,setItem:(k,v)=>window._saved=v}})</script><script id="data"')
 page.set_content(html)
 assert page.evaluate('Object.values(D).every(x=>x.quiz.length===12&&x.cards.length===6&&x.typing.length===3&&x.writing.length===7)')
 page.locator('#daily').click();page.locator('[data-choice="1"]').click();assert 'Верно' in page.locator('#feedback').inner_text();page.locator('#next').click()
 page.locator('#nav button[data-go="cards"]').click();page.locator('#recall').fill('обоснование');page.locator('#reveal').click();page.locator('#sentence').fill('Подготовьте обоснование проекта.');page.locator('#remember').click()
 page.locator('#nav button[data-go="typing"]').click();page.locator('#typed').fill(page.evaluate('lang().typing[0]'));page.locator('#finish').click();assert '100%' in page.locator('#feedback').inner_text()
 page.locator('#nav button[data-go="writing"]').click();page.locator('#draft').fill('Черновик для проверки.');page.locator('#review').click();page.locator('#draft').fill('Итоговая версия.');page.locator('[data-rubric="0"]').check();page.locator('#savework').click();assert '1/5' in page.locator('#feedback').inner_text()
 page.locator('#nav button[data-go="history"]').click();assert page.locator('pre').count()==2
 assert page.evaluate('JSON.parse(window._saved).events.length')==4
 assert page.evaluate('validBackup(JSON.parse(window._saved)) && !validBackup({version:1})')
 for code in ['en','uz','uzc']:
  page.locator('#lang').select_option(code);page.locator('#daily').click();page.locator('[data-choice="0"]').click();page.locator('#nav button[data-go="writing"]').click();assert page.locator('#task option').count()==7
 page.set_viewport_size({'width':390,'height':844});page.locator('#navmobile button[data-go="home"]').click();assert page.evaluate('document.documentElement.scrollWidth')<=390
 page.locator('.top button[data-go="settings"]').click();assert not errors
 print('PASS: content counts, quiz, recall, typing, writing revision, history, mocked persistence, backup validation, 4 language variants, mobile navigation, no JS errors')
 b.close()
