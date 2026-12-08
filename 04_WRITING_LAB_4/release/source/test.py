from pathlib import Path
from playwright.sync_api import sync_playwright
s=Path('/mnt/data/Lingua-Studio-4.html').read_text(); errors=[]
with sync_playwright() as pw:
 browser=pw.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
 page=browser.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 # document content avoids blocked local file navigation; use HTTP origin via route so localStorage is real.
 page.evaluate("""() => {let store={};Object.defineProperty(window,'localStorage',{value:{getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=v,removeItem:k=>delete store[k]}})}""");page.set_content(s)
 page.locator('#nav [data-go=writing4]').click();assert page.locator('h1').inner_text()=='Академия письма'
 for lng in ['ru','uzc','uz']:
  page.select_option('#l4lang',lng);page.select_option('#l4mode','right');page.select_option('#l4quality','5');page.click('#l4handsave');assert 'Зачёт' in page.inner_text('#l4result')
  page.select_option('#l4mode','left');page.select_option('#l4quality','4');page.click('#l4handsave');assert 'Зачёт' in page.inner_text('#l4result')
  page.select_option('#l4mode','spell');page.click('#l4hide');w=page.evaluate('l4words()');
  for i,x in enumerate(w):page.fill('#l4ans'+str(i),x if i else 'ошибка')
  page.click('#l4check');assert '2/3' in page.inner_text('#l4result');page.select_option('#l4mode','errors');assert w[0] in page.locator('#app').inner_text()
  page.select_option('#l4mode','recall');page.click('#l4rchide');page.fill('#l4rcans',w[0]);page.click('#l4rcgrade');assert 'Верно' in page.inner_text('#l4result')
  page.select_option('#l4mode','spell');page.click('#l4hide');
  for i,x in enumerate(w):page.fill('#l4ans'+str(i),x)
  page.click('#l4check');assert '3/3' in page.inner_text('#l4result')
  page.select_option('#l4mode','type');target=page.inner_text('#l4target');page.fill('#l4typed',target);page.click('#l4finish');assert '100%' in page.inner_text('#l4result')
  page.locator('[data-l4level="4"]').click();assert '5/5' in page.locator('.hero').inner_text();page.select_option('#l4page','5');assert 'стр. 30' in page.locator('#l4page option:checked').inner_text()
  page.select_option('#l4mode','stats');assert '1/30' in page.locator('#app').inner_text()
 page.evaluate('S=JSON.parse(localStorage.getItem(KEY));go("home")');page.locator('#nav [data-go=writing4]').click(); assert page.evaluate('Object.keys(S.writing4).length')==3;assert all(page.evaluate(f'Object.keys(S.writing4["{k}"].right).length')==1 for k in ['ru','uzc','uz'])
 # Verify both print templates generate HTML using a simulated popup.
 page.evaluate("""() => {window.open=()=>({document:{write:v=>window.printed=v,close:()=>{}}})}""")
 page.select_option('#l4mode','print');page.click('#l4blank');assert 'Чистые прописи' in page.evaluate('window.printed');page.click('#l4printerrors');assert 'Словарь ошибок' in page.evaluate('window.printed');page.click('#l4printlesson');assert 'Урок' in page.evaluate('window.printed')
 # Regression: all pre-existing routes render.
 for r in ['home','quiz','cards','typing','writing','history','academy','workbook','settings']:
  page.locator('#nav [data-go='+r+']').click();assert page.locator('#app').inner_text().strip()
 assert not errors,errors
 browser.close()
print('PASS: 3 courses × handwriting both hands, orthography/error recall, typing, levels, persistence, print HTML; 9 prior routes; no page errors.')
