from pathlib import Path
import re, shutil, json
P=Path(__file__).resolve().parent; prev=P.parent/'grammar242'
names=['Grand-Grammar-Academy-2.4.1','Grammar-02-Noun-Intelligence','Grammar-03-Article-Intelligence','Grammar-04-Pronoun-Intelligence','Grammar-05-Quantifier-Intelligence']
books=['Grammar-01-Sentence-Foundation',*names[1:]]
links=[f'../part{i+1:02}/{n}.html' for i,n in enumerate(names)]
for i in range(3):
 d=P/f'part{i+1:02}';d.mkdir(exist_ok=True)
 for f in [names[i]+'.html',books[i]+'-100p.pdf',f'Grammar-{i+1:02}-Answer-Key-20p.pdf']:
  shutil.copy2(prev/d.name/f,d/f)
def update_map(s,i):
 s=s.replace('2.4.2','2.4.3').replace('START-1.13.html','START-1.14.html')
 s=s.replace('Части 01–03 доступны в общем комплекте; части 04–25 запланированы.','Части 01–05 доступны в общем комплекте; части 06–25 запланированы.').replace('Части 01–03 реализованы. Остальные в плане.','Части 01–05 реализованы. Остальные в плане.').replace('Части 02–03 доступны через общий каталог. Части 04–25 запланированы.','Части 01–05 доступны через общий каталог. Части 06–25 запланированы.').replace('Части 01–03 доступны через общий каталог. Остальные запланированы.','Части 01–05 доступны через общий каталог. Остальные запланированы.')
 # only change map navigation, keeping storage keys and quiz data unchanged
 s=s.replace("i<3?'Доступно':'План'","i<5?'Доступно':'План'")
 s=re.sub(r"i===\d\?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<3\?'<p>100 страниц · 10 уроков</p><a href=\"'\+\[[^\]]+\]\[i\]\+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц \(план\)</p>'",lambda m:f"i==={i}?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<5?'<p>100 страниц · 10 уроков</p><a href=\"'+{json.dumps(links)}[i]+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц (план)</p>'",s)
 assert 'i<5?' in s and f'i==={i}?' in s and links[4] in s, i
 return s
for i in range(3):
 f=P/f'part{i+1:02}'/(names[i]+'.html');f.write_text(update_map(f.read_text(),i))
for part,title,ru in [('04','Pronoun Intelligence','Местоимения'),('05','Quantifier Intelligence','Количественные конструкции')]:
 d=P/f'part{part}';out=[]
 for ch in re.split(r'(?m)^# ',(d/'content.txt').read_text())[1:]:
  lines=ch.strip().splitlines();out.append('# '+lines[0]);out.extend(lines[1:]);cs=[l.split('|')[1:] for l in lines if l.startswith('C|')];fs=[l.split('|')[1:] for l in lines if l.startswith('F|')]
  for a,b,w in cs:
   a0=a.split();cut=max(1,len(a0)//2);out.append('V|'+' '.join(a0[:cut])+'|'+' '.join(a0[cut:])+'|'+w)
  rd=next(l.split('|')[2] for l in lines if l.startswith('READ|'));sentences=re.split(r'(?<=[.!?])\s+',rd);assert len(sentences)==4,(lines[0],sentences)
  for j,a in enumerate(sentences,1):out.append(f'B|{a}|Восстановите предложение {j} из текста урока по памяти.')
  # Every editor question gives the precise replacement target, not a claim that an alternate natural sentence is always wrong.
  es=[]
  for q,a,w in fs:
   m=re.search(r'\(([^()/]+/[^()/]+)\)',q)
   if not m or '___' not in q:continue
   wrong=next((o for o in m[1].split('/') if o.casefold()!=a.casefold()),None)
   if wrong is None:continue
   q=q[:m.start()].replace('___','['+wrong+']')+q[m.end():]
   es.append((q.strip()+' — замените форму в квадратных скобках.',a,w))
  assert len(es)>=3,lines[0]
  for q,a,w in es[:3]:out.append(f'E|{q}|{a}|{w}')
 (d/'units.txt').write_text('\n'.join(out)+'\n')
 b=(prev/'part03/build.py').read_text().replace('PART 03',f'PART {part}').replace('Grammar-03-Article-Intelligence',names[int(part)-1]).replace('Grammar-03-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('ARTICLE INTELLIGENCE',title.upper())
 # More space in key pages for new explanations, maintain print legibility.
 b=b.replace("9.6,after=5","9.4,after=4").replace('self.rule(n,17)','self.rule(n,15)')
 (d/'build.py').write_text(b)
 s=(prev/'part03/app-template.html').read_text().replace('Part 03 · Article Intelligence',f'Part {part} · {title}').replace('Grammar-03-Article-Intelligence',names[int(part)-1]).replace('Grammar-03-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part03.v1',f'part{part}.v1').replace("part:'03'",f"part:'{part}'").replace("x.part==='03'",f"x.part==='{part}'").replace('Активная часть 03',f'Активная часть {part}').replace('Артикли: форма',ru+': форма').replace('<h2>Артикли</h2>',f'<h2>{ru}</h2>').replace('grammar-part03-progress.json',f'grammar-part{part}-progress.json')
 # Restore old navigation list before substituting the expanded list (name substitution also touched old part03 link).
 s=s.replace(f'../part03/{names[int(part)-1]}.html',links[2]);s=update_map(s,int(part)-1)
 s=s.replace('https://dictionary.cambridge.org/grammar/british-grammar/nouns-uncountable-and-countable','https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference/pronouns').replace('Cambridge · Nouns','British Council · Pronouns').replace('https://dictionary.cambridge.org/grammar/british-grammar/articles','https://dictionary.cambridge.org/grammar/british-grammar/quantifiers').replace('Cambridge · Articles','Cambridge · Quantifiers')
 (d/'app-template.html').write_text(s)
 t=(prev/'part03/test.py').read_text().replace('Grammar-03-Article-Intelligence',names[int(part)-1]).replace('Grammar-03-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part03.v1',f'part{part}.v1').replace("count('Доступно')==3,'three released parts, 22 planned'","count('Доступно')==5,'five released parts, 20 planned'")
 t=t.replace("nav('Обзор');page.locator('#mix')", "wrongpart=dict(content,part='02');page.locator('#import').set_input_files({'name':'wrongpart.json','mimeType':'application/json','buffer':json.dumps(wrongpart).encode()});page.wait_for_function(\"document.getElementById('backupMsg').textContent.includes('отклонён')\");ck(True,'different part backup rejected');nav('Обзор');page.locator('#mix')")
 (d/'test.py').write_text(t)
