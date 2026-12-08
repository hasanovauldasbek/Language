from playwright.sync_api import sync_playwright
from pathlib import Path
import json
P=Path(__file__).parent
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox']);pg=b.new_page(viewport={'width':1440,'height':1000});errors=[];pg.set_default_timeout(5000);pg.on('pageerror',lambda e:errors.append(str(e)));pg.set_content("<script>const mem={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>mem[k]||null,setItem:(k,v)=>mem[k]=String(v)}})</script>"+(P/'Davlat-Xizmati-PRO.html').read_text());pg.wait_for_selector('.levels');pg.screenshot(path=str(P/'app-preview.png'))
 for script in ['cyr','lot']:
  pg.select_option('#script',script);pg.evaluate("go('diag')")
  for i in range(12):pg.locator(f'input[name=q{i}]').nth(int(i%2==0)).check() # correct index 1 for even, 0 for odd
  pg.get_by_role('button',name='Проверить',exact=True).click();assert '12/12' in pg.locator('#result').inner_text()
  pg.evaluate('lesson(1)');pg.fill('#draft','Учебный ответ');[pg.check('#c'+str(i)) for i in range(1,4)];pg.get_by_role('button',name='Отметить самопроверку').click();assert 'Самопроверка отмечена' in pg.locator('#feedback').inner_text();pg.fill('#handScore','4');pg.get_by_role('button',name='Записать',exact=True).click()
  pg.evaluate("go('vocab')");pg.get_by_role('button',name='Случайное слово').click();word=pg.locator('#recallSample').inner_text();pg.fill('#recallInput','wrong');pg.get_by_role('button',name='Проверить',exact=True).click();assert 'Правильно' in pg.locator('#recallResult').inner_text();pg.fill('#recallInput',word);pg.get_by_role('button',name='Проверить',exact=True).click();assert 'Верно' in pg.locator('#recallResult').inner_text()
  pg.evaluate('typingLevel()');target=pg.locator('.model').inner_text();pg.fill('#typed',target);pg.get_by_role('button',name='Завершить',exact=True).click();assert '100%' in pg.locator('#typeResult').inner_text()
  pg.evaluate("go('models')");pg.get_by_role('button',name='Открыть шаблон в редакторе').click();pg.get_by_role('button',name='Проверить черновик').click();assert 'незаполненные поля' in pg.locator('#lintResult').inner_text()
  pg.evaluate("go('evidence')");pg.fill('#claim','85%');pg.fill('#source','Учебная таблица');pg.select_option('#verified','fictional');pg.get_by_role('button',name='Добавить запись').click();assert '85%' in pg.locator('#view').inner_text()
  pg.evaluate("go('capstone')");pg.locator('textarea').fill('Раздел 1');pg.get_by_role('button',name='Следующий раздел →').click();pg.locator('textarea').fill('Раздел 2');assert '2/20' in pg.locator('.tag').inner_text()
  with pg.expect_download() as info:pg.get_by_role('button',name='Скачать отчёт TXT').click()
  assert info.value.suggested_filename=='report-draft.txt'
 assert pg.evaluate("JSON.parse(localStorage.getItem(KEY)).lot.diag")==12;assert pg.evaluate('Object.keys(state.cyr.completed).length')==1 and pg.evaluate('Object.keys(state.lot.completed).length')==1
 pg.set_viewport_size({'width':390,'height':844});pg.evaluate("go('home')");assert pg.evaluate('document.documentElement.scrollWidth <= innerWidth');pg.screenshot(path=str(P/'app-mobile.png'))
 assert not errors,errors
 print('PASS: both scripts, diagnosis, lessons, handwriting log, recall, typing, templates, lint, evidence, report export, simulated storage, mobile layout; JS errors:',errors)
 b.close()
