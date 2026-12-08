from pathlib import Path
import re,shutil
P=Path(__file__).parent
base=P/'part01'; prev=Path('/mnt/data/grammar241')
base.mkdir(exist_ok=True)
for f in ['Grand-Grammar-Academy-2.4.1.html','Grammar-01-Sentence-Foundation-100p.pdf','Grammar-01-Answer-Key-20p.pdf']:
 shutil.copy2(prev/f,base/f)
for part,name,title,ru in [('02','Noun-Intelligence','Noun Intelligence','Существительные'),('03','Article-Intelligence','Article Intelligence','Артикли')]:
 d=P/f'part{part}'; chunks=re.split(r'(?m)^# ',(P/'content.txt').read_text())[1:];out=[]
 for chunk in chunks:
  lines=chunk.strip().splitlines(); p,en,r=lines[0].split('|');
  if p!=part:continue
  out.append('# '+en+'|'+r);out.extend(lines[1:]); cs=[l.split('|')[1:] for l in lines if l.startswith('C|')];fs=[l.split('|')[1:] for l in lines if l.startswith('F|')]
  for a,b,why in cs:
   w=a.split(); cut=max(1,len(w)//2);out.append('V|'+' '.join(w[:cut])+'|'+' '.join(w[cut:])+'|'+why)
  rd=next(l.split('|')[2] for l in lines if l.startswith('READ|')); sentences=re.split(r'(?<=[.!?])\s+',rd);assert len(sentences)==4
  for i,a in enumerate(sentences,1):out.append(f'B|{a}|Восстановите предложение {i} из текста урока по памяти.')
  es=[]
  for q,a,w in fs:
   m=re.search(r'\(([^()/]+/[^()/]+)\)',q)
   if not m or '___' not in q:continue
   opts=m[1].split('/');wrong=next((o for o in opts if o.lower()!=a.lower()),None)
   if not wrong:continue
   # target form only; retain context, explicitly require replacement
   es.append((q[:m.start()].replace('___',wrong)+q[m.end():]+' — замените ошибочную форму (только замену; — = нет артикля).',a,w))
  # first two units have no choice format; choose clearly wrong examples
  if en=='Possessive nouns':
   es=[("Исправьте: the childrens' books (книги детей; вся группа)","the children's books",'Children — plural без -s; добавляем apostrophe + s.'),("Исправьте: the two desk's (два стола; вся группа)",'the two desks','Апостроф не образует plural.'),("Исправьте: the managers's office (офис нескольких руководителей; вся группа)","the managers' office",'После regular plural на -s нужен только апостроф.') ]
  if len(es)<3:
   for a,b,w in cs:
    if len(es)>=3:break
    es.append((f'Исправьте форму по образцу правила: {b} (напишите всю группу)',a,w))
  for q,a,w in es[:3]:out.append(f'E|{q}|{a}|{w}')
 (d/'units.txt').write_text('\n'.join(out)+'\n')
 b=(prev/'build.py').read_text().replace('PART 01',f'PART {part}').replace('Grammar-01-Sentence-Foundation-100p.pdf',f'Grammar-{part}-{name}-100p.pdf').replace('Grammar-01-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('SENTENCE FOUNDATION',title.upper()).replace('Grand-Grammar-Academy-2.4.1.html',f'Grammar-{part}-{name}.html')
 # wrap visual examples, avoid rendering overlap; tighter ruled spaces for long prompts
 b=b.replace("self.c.setFillColor(pale);self.c.roundRect(M,self.y-31,width,31,5,fill=1,stroke=0);self.c.setFillColor(green);self.c.setFont('Bold',12);self.c.drawString(M+10,self.y-20,a);self.c.setFillColor(ink);self.c.setFont('Reg',12);self.c.drawString(M+15+pdfmetrics.stringWidth(a,'Bold',12),self.y-20,b);self.y-=39;self.p(why,10,False,muted,after=10)","self.p(a+'  '+b,13,True,green,after=4);self.p(why,10,False,muted,after=10)")
 b=b.replace('self.rule(n,20)','self.rule(n,17)').replace("9.4,after=6","9.1,after=4")
 (d/'build.py').write_text(b)
 s=(prev/'app-template.html').read_text().replace('2.4.1','2.4.2').replace('Part 01 · Sentence Foundation',f'Part {part} · {title}').replace('Grammar-01-Sentence-Foundation-100p.pdf',f'Grammar-{part}-{name}-100p.pdf').replace('Grammar-01-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('lingua.grandgrammar.v241',f'lingua.grandgrammar.part{part}.v1').replace('({version:1,records:',f"({{version:1,part:'{part}',records:").replace('x.version===1&&','x.version===1&&x.part===\''+part+'\'&&').replace('Активная часть 01 / 25',f'Активная часть {part} / 25').replace('Постройте правильное предложение',ru).replace('От базовой структуры S + V до связного рабочего сообщения.',f'{ru}: форма, значение и употребление в контексте.').replace('Части 02–25 пока запланированы. Доступен полный первый том.','Части 01–03 доступны в общем комплекте; части 04–25 запланированы.').replace('Часть 01 реализована. Следующие части не обозначаются как готовые.','Части 01–03 реализованы. Остальные в плане.').replace("i===0?'Доступно':'План'","i<3?'Доступно':'План'").replace("i===0?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':'<p class=\"muted\">100 страниц (план)</p>'",f"i==={int(part)-1}?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<3?'<p>100 страниц · 10 уроков</p><a href=\"'+['../part01/Grand-Grammar-Academy-2.4.1.html','../part02/Grammar-02-Noun-Intelligence.html','../part03/Grammar-03-Article-Intelligence.html'][i]+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц (план)</p>'")
 s=s.replace('<div><a class="btn" href=', '<div><a class="btn" href="../START-GRAMMAR.html">Все части</a> <a class="btn" href=',1).replace('grammar-academy-progress.json',f'grammar-part{part}-progress.json').replace('href="../../START-1.12.html"','href="../../../START-1.13.html"')
 s=s.replace("return norm(s)===norm(q.a)","if(q.a==='—')return ['—','-','zero','no article'].includes(s.trim().toLowerCase());return norm(s)===norm(q.a)")
 s=s.replace('https://dictionary.cambridge.org/grammar/british-grammar/sentences','https://dictionary.cambridge.org/grammar/british-grammar/nouns-uncountable-and-countable').replace('Cambridge · Sentences','Cambridge · Nouns').replace('https://dictionary.cambridge.org/grammar/british-grammar/word-order-structures','https://dictionary.cambridge.org/grammar/british-grammar/articles').replace('Cambridge · Word order','Cambridge · Articles')
 (d/'app-template.html').write_text(s)
 t=(prev/'test.py').read_text().replace('Grammar-01-Sentence-Foundation-100p.pdf',f'Grammar-{part}-{name}-100p.pdf').replace('Grammar-01-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('Grand-Grammar-Academy-2.4.1.html',f'Grammar-{part}-{name}.html').replace('lingua.grandgrammar.v241',f'lingua.grandgrammar.part{part}.v1').replace("count('Доступно')==1,'one released part, 24 planned'","count('Доступно')==3,'three released parts, 22 planned'")
 (d/'test.py').write_text(t)
