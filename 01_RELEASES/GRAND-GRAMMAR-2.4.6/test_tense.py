from pathlib import Path
from playwright.sync_api import sync_playwright
import fitz
P=Path(__file__).parent;logs=[]
def ck(x,msg):
 assert x,msg;logs.append('PASS '+msg)
with sync_playwright() as pw:
 b=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);p=b.new_page(viewport={'width':1280,'height':900});errors=[];p.on('pageerror',lambda e:errors.append(str(e)));p.set_content((P/'TENSE-LAB.html').read_text())
 ck(p.locator('#buttons button').count()==12,'12 tense choices');
 for i in range(12):
  p.locator('#buttons button').nth(i).click();ck(p.locator('#primary h2').inner_text()==p.locator('#buttons button').nth(i).inner_text() and p.locator('#primary svg').count()==1,f'primary model {i+1}')
  p.locator('#comparison').select_option(str(i));ck(p.locator('#secondary h2').inner_text()==p.locator('#buttons button').nth(i).inner_text(),f'comparison {i+1}')
 p.locator('#buttons button').nth(0).click();p.locator('#comparison').select_option('2');p.screenshot(path=str(P/'tense-lab-preview.png'),animations='disabled');
 for i in range(12):
  p.locator('#opts button').nth(i%3).click();ck(p.locator('#feedback').inner_text().startswith('Верно.'),f'quiz {i+1}');p.locator('#next').click()
 ck('12/12' in p.locator('#prompt').inner_text(),'final score');p.locator('#reset').click();p.locator('#opts button').nth(1).click();ck('Сравните:' in p.locator('#feedback').inner_text(),'wrong feedback');p.locator('#reset').click();ck('верно 0' in p.locator('#status').inner_text(),'reset');p.set_viewport_size({'width':390,'height':844});ck(p.evaluate('document.documentElement.scrollWidth<=window.innerWidth'),'mobile no horizontal overflow');ck(not errors,'no JS errors');b.close()
for n in range(9,14):
 d=P/f'part{n:02}';pdf=next(d.glob('*-100p.pdf'));key=next(d.glob('*-20p.pdf'))
 for f,indices in [(pdf,[0,3,4,5,6,8,99]),(key,[0,19])]:
  doc=fitz.open(f)
  for i in indices:doc[i].get_pixmap(matrix=fitz.Matrix(1.25,1.25),alpha=False).save(d/(f.stem+f'-preview-{i+1:03}.png'))
(P/'tense-lab-tests.txt').write_text(str(len(logs))+' checks passed\n'+'\n'.join(logs)+'\n');print(len(logs),'checks passed')
