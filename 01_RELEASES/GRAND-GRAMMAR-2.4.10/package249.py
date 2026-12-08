from pathlib import Path
import hashlib, zipfile, json, shutil, html, re
from html.parser import HTMLParser
P=Path(__file__).resolve().parent;ROOT=P.parent
old=ROOT/'LINGUA-STUDIO-MASTER-1.19.zip';new=ROOT/'LINGUA-STUDIO-MASTER-1.20.zip';prefix='01_RELEASES/GRAND-GRAMMAR-2.4.9/'
parts=['Sentence Foundation','Noun Intelligence','Article Intelligence','Pronoun Intelligence','Quantifier Intelligence','Adjective Intelligence','Adverb Intelligence','Preposition Intelligence','Present Intelligence','Past Intelligence','Future Intelligence','Perfect Intelligence','Tense Integration','Verb Intelligence','Modal Intelligence','Question Intelligence','Passive Intelligence','Conditional Intelligence','Reported Speech','Infinitive & Gerund','Clause Intelligence','Complex Sentence','Advanced Grammar','Professional Grammar','Academic & IELTS Grammar']
apps=['part01/Grand-Grammar-Academy-2.4.1.html']+[f'part{i:02}/Grammar-{i:02}-{parts[i-1].replace(" ","-")}.html' for i in range(2,26)]
books=[f'part{i:02}/Grammar-{i:02}-{parts[i-1].replace(" ","-")}-100p.pdf' for i in range(1,26)]
keys=[f'part{i:02}/Grammar-{i:02}-Answer-Key-20p.pdf' for i in range(1,26)]
css='''*{box-sizing:border-box}body{margin:0;background:#f4f6f2;color:#203833;font:16px/1.55 system-ui}header{background:#173b31;color:white;padding:32px max(24px,calc((100vw - 1100px)/2))}header p,header small{color:#c5dccf}h1{margin:4px 0;font-size:clamp(26px,4vw,40px)}main{max-width:1140px;margin:auto;padding:22px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:14px}.tile{background:white;border:1px solid #d4dfd6;border-radius:14px;padding:19px}a{color:#245d49;overflow-wrap:anywhere}.btn{display:inline-block;background:#245d49;color:white;padding:9px 14px;text-decoration:none;border-radius:8px}.label{color:#567568;font-size:12px;letter-spacing:.08em}h2{margin:7px 0;font-size:21px}.bar{height:12px;background:#dae5dc;border-radius:10px;overflow:hidden}.bar span{display:block;width:100%;height:100%;background:#39785f}.available{border-top:4px solid #39785f}'''
def doc(title,subtitle,body):return f'<!doctype html><html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{html.escape(title)}</title><style>{css}</style></head><body><header><small>LINGUA STUDIO / ENGLISH 2.4.9</small><h1>{html.escape(title)}</h1><p>{html.escape(subtitle)}</p></header><main>{body}</main></body></html>'
items=[]
for i,title in enumerate(parts):
 num=f'{i+1:02}';c=f'<div class="label">PART {num} · '+('ДОСТУПНО' if i<25 else 'ПЛАН')+f'</div><h2>{html.escape(title)}</h2>'
 if i<25:c+=f'<p>10 уроков · 260 проверяемых заданий · 100 страниц + ключи</p><a class="btn" href="{apps[i]}">Открыть курс</a><p><a href="{books[i]}">Тетрадь</a> · <a href="{keys[i]}">Ключи</a></p>'
 else:c+='<p>100 страниц — запланировано</p>'
 items.append(f'<section class="tile {"available" if i<25 else ""}">{c}</section>')
portal=doc('Grand Grammar Academy','Двадцать пять самостоятельных курсов · единый центр запуска','<section class="tile"><h2>2500 / 2500 основных страниц</h2><div class="bar"><span></span></div><p>100% подготовлено · 6500 проверяемых заданий. Прогресс обучения хранится отдельно для каждой части.</p><p><a class="btn" href="TENSE-LAB.html">Visual Tense Laboratory · 12 моделей</a></p><p><a class="btn" href="CONSTRUCTION-LAB.html">Construction Intelligence Lab · 72 задания</a></p><p><a class="btn" href="TRANSFORMATION-LAB.html">Transformation Intelligence Lab · 30 заданий</a></p><p><a class="btn" href="COHESION-LAB.html">Cohesion Intelligence Lab · 30 заданий</a></p><p><a class="btn" href="MASTERY-LAB.html">Mastery Intelligence Lab · 30 заданий</a></p><p><a class="btn" href="CAPSTONE-WRITING.html">Capstone Writing Studio · 3 кейса</a></p><p><a href="GRAMMAR-ROADMAP.md">Дорожная карта</a> · <a href="README.md">Инструкция и ограничения</a></p></section><h2>25 учебных частей</h2><div class="grid">'+''.join(items)+'</div>')
(P/'START-GRAMMAR.html').write_text(portal)
road=(P/'GRAMMAR-ROADMAP.md').read_text()
class Links(HTMLParser):
 def __init__(self):super().__init__();self.links=[]
 def handle_starttag(self,tag,attrs):
  if tag=='a':self.links.extend(v for k,v in attrs if k=='href')
for a in apps+books+keys:assert (P/a).is_file(),a
p=Links();p.feed(portal);assert all((P/l).is_file() for l in p.links)
# Verify old and new app navigation and source data, use actual browser DOM for all 25.
from playwright.sync_api import sync_playwright
checks=[]
with sync_playwright() as pw:
 br=pw.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox','--disable-dev-shm-usage']);page=br.new_page(viewport={'width':1280,'height':900});page.set_content(portal);assert page.locator('.available').count()==25 and page.locator('.grid .tile').count()==25;page.screenshot(path=str(P/'portal-preview.png'),animations='disabled');checks.append('PASS portal 25 available / 25 entries; all portal links present')
 for i,f in enumerate(apps):
  errors=[];page=br.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
  raw=(P/f).read_text();stub="<script>Object.defineProperty(window,'localStorage',{value:{getItem:()=>null,setItem:()=>{}},configurable:true});</script>";page.set_content(raw.replace('<body>','<body>'+stub));page.locator('#continue').wait_for();page.locator('#nav button').get_by_text('Карта 25 частей',exact=True).click();assert page.locator('#stage .pill').all_text_contents().count('Доступно')==25;assert page.locator('#stage .topic').count()==25
  for href in page.locator('#stage a').evaluate_all('(as)=>as.map(a=>a.getAttribute("href"))'):assert ((P/f).parent/href).is_file(),href
  assert not errors,errors;checks.append(f'PASS part {i+1:02}: loads, 25 accessible / 25 parts, links resolve');page.close()
 br.close()
(P/'integration-tests.txt').write_text('\n'.join(checks)+'\n')
files=[f for f in P.rglob('*') if f.is_file() and '__pycache__' not in f.parts and f.suffix not in ['.log','.zip'] and f.name not in ['master-validation.txt','prepare.py']]
release=ROOT/'ENGLISH-2.4.9-Grand-Grammar-Parts-01-25.zip'
with zipfile.ZipFile(release,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in files:z.write(f,f.relative_to(P).as_posix())
with zipfile.ZipFile(release) as z:assert z.testzip() is None
shutil.copyfile(old,new)
start=doc('LINGUA STUDIO MASTER 1.20','Grand Grammar Academy · Parts 01–25','<section class="tile"><h2>ENGLISH 2.4.9</h2><p>Двадцать пять самостоятельных грамматических курсов; 2500 основных страниц + 500 ключей.</p><a class="btn" href="'+prefix+'START-GRAMMAR.html">Открыть Grammar Academy</a></section><section class="tile"><h2>Все прежние академии</h2><p>Каталог MASTER 1.19 и все более ранние версии.</p><a class="btn" href="START-1.19.html">Исторический каталог</a></section>')
with zipfile.ZipFile(old) as a:oldnames=a.namelist();assert len(oldnames)==len(set(oldnames));oldhash={n:hashlib.sha256(a.read(n)).hexdigest() for n in oldnames}
with zipfile.ZipFile(new,'a',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in files:z.write(f,prefix+f.relative_to(P).as_posix())
 z.writestr('START-1.20.html',start);z.writestr('03_MANAGEMENT/GRAMMAR-ROADMAP-1.20.md',road)
 hashes={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()};assert all(hashes[n]==h for n,h in oldhash.items());z.writestr('03_MANAGEMENT/SHA256SUMS-1.20.txt','\n'.join(h+'  '+n for n,h in hashes.items())+'\n')
with zipfile.ZipFile(new) as z:
 assert len(z.namelist())==len(set(z.namelist()))
 result=f'Master entries: {len(z.namelist())}; unchanged old entries: {len(oldnames)}; computed SHA256: {len(hashes)}; bytes: {new.stat().st_size}; standalone entries: {len(files)}'
print('\n'.join(checks));print(result);(P/'master-validation.txt').write_text(result+'\n')
