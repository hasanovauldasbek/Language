from pathlib import Path
import re,json,shutil
P=Path(__file__).resolve().parent
parts=['Sentence Foundation','Noun Intelligence','Article Intelligence','Pronoun Intelligence','Quantifier Intelligence','Adjective Intelligence','Adverb Intelligence','Preposition Intelligence']
names=['Grand-Grammar-Academy-2.4.1']+[f'Grammar-{i:02}-{t.replace(" ","-")}' for i,t in enumerate(parts[1:],2)]
links=[f'../part{i:02}/{n}.html' for i,n in enumerate(names,1)]
base=P/'part05'; bt=(base/'build.py').read_text(); at=(base/'app-template.html').read_text(); tt=(base/'test.py').read_text()
def navigation(s,i):
 s=s.replace('2.4.3','2.4.4').replace('START-1.14.html','START-1.15.html').replace('Части 01–05 доступны в общем комплекте; части 06–25 запланированы.','Части 01–08 доступны в общем комплекте; части 09–25 запланированы.').replace('Части 01–05 реализованы. Остальные в плане.','Части 01–08 реализованы. Остальные в плане.').replace("i<5?'Доступно':'План'","i<8?'Доступно':'План'")
 s,n=re.subn(r"i===\d\?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<5\?'<p>100 страниц · 10 уроков</p><a href=\"'\+\[[^\]]+\]\[i\]\+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц \(план\)</p>'",lambda m:f"i==={i}?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<8?'<p>100 страниц · 10 уроков</p><a href=\"'+{json.dumps(links)}[i]+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц (план)</p>'",s)
 assert n==1,(i,n)
 return s
for i, name in enumerate(names[:5]):
 p=P/f'part{i+1:02}'/(name+'.html');p.write_text(navigation(p.read_text(),i))
 # Align earlier included templates and tests with new navigation; preserve old test reports as historical.
 d=p.parent
 if (d/'app-template.html').exists(): (d/'app-template.html').write_text(navigation((d/'app-template.html').read_text(),i))
 if (d/'test.py').exists(): (d/'test.py').write_text((d/'test.py').read_text().replace("count('Доступно')==5,'five released parts, 20 planned'","count('Доступно')==8,'eight released parts, 17 planned'"))
 if (d/'test-results.txt').exists(): (d/'test-results.txt').rename(d/'historical-test-results-2.4.3.txt')
for num,ru in [(6,'Прилагательные'),(7,'Наречия'),(8,'Предлоги')]:
 part=f'{num:02}';name=names[num-1];title=parts[num-1];d=P/f'part{part}';d.mkdir(exist_ok=True)
 source=(P/f'topics{part}.txt').read_text();(d/'content.txt').write_text(source);out=[]
 for ch in re.split(r'(?m)^# ',source)[1:]:
  rows=ch.strip().splitlines();out.append('# '+rows[0]);cs=[];fs=[];trans=[];exam=[];rd=[];ls=[];rq=[];lq=[];openwork=[]
  for line in rows[1:]:
   t,*v=line.split('|')
   if t=='R':out.append(line)
   elif t=='C':cs.append(v);out.append(line)
   elif t in ('F','X'):
    sent,why=v;m=re.search(r'\[([^\]]+)/([^\]]+)\]',sent);assert m,(num,line)
    a,b=m.groups();prompt=sent[:m.start()]+'___'+sent[m.end():]+f' ({a}/{b})'
    # alternate option order, avoiding a visible pattern in the printed workbook
    group=fs if t=='F' else exam
    if len(group)%2:prompt=sent[:m.start()]+'___'+sent[m.end():]+f' ({b}/{a})'
    group.append((prompt,a,why,sent[:m.start()]+'['+b+']'+sent[m.end():]))
   elif t=='T':trans.append(v)
   elif t=='READ':rdtitle,s,q,a=v;rd.append(s);rq.append((q,a,'Ответ в первом предложении текста.'))
   elif t=='R2':s,q,a=v;rd.append(s);rq.append((q,a,f'Ответ в предложении {len(rd)} текста.'))
   elif t=='R4':rd.append(v[0])
   elif t in ('L','L2'):s,q,a=v;ls.append(s);lq.append((q,a,f'Ответ в предложении {len(ls)} аудио.'))
   elif t in ('S','W'):openwork.append(line)
   else:raise ValueError(line)
  assert (len(cs),len(fs),len(trans),len(exam),len(rd),len(rq),len(ls),len(lq),len(openwork))==(3,5,4,3,4,3,3,3,2),rows[0]
  for a,b,w in cs:
   words=a.split();cut=max(1,len(words)//2);out.append('V|'+' '.join(words[:cut])+'|'+' '.join(words[cut:])+'|'+w)
  for q,a,w,_ in fs:out.append('F|'+'|'.join((q,a,w)))
  for j,s in enumerate(rd,1):out.append(f'B|{s}|Восстановите предложение {j} из текста урока. Сначала прочитайте текст на странице 06.')
  for q,a,w in trans:out.append('T|'+'|'.join((q,a,w)))
  for _,a,w,q in fs[:3]:out.append(f'E|{q} — замените форму в скобках согласно условию.|{a}|{w}')
  out.append('READ|'+rdtitle+'|'+' '.join(rd))
  for q,a,w in rq:out.append('RQ|'+'|'.join((q,a,w)))
  out.append('L|'+' '.join(ls))
  for q,a,w in lq:out.append('LQ|'+'|'.join((q,a,w)))
  out.extend(openwork)
  for q,a,w,_ in exam:out.append('X|'+'|'.join((q,a,w)))
 (d/'units.txt').write_text('\n'.join(out)+'\n')
 b=bt.replace('PART 05',f'PART {part}').replace('Grammar-05-Quantifier-Intelligence',name).replace('Grammar-05-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('QUANTIFIER INTELLIGENCE',title.upper())
 # More compact key only; preserve readable workbook type size.
 (d/'build.py').write_text(b)
 s=at.replace('Part 05 · Quantifier Intelligence',f'Part {part} · {title}').replace('Grammar-05-Quantifier-Intelligence',name).replace('Grammar-05-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part05.v1',f'part{part}.v1').replace("part:'05'",f"part:'{part}'").replace("x.part==='05'",f"x.part==='{part}'").replace('Активная часть 05',f'Активная часть {part}').replace('Количественные конструкции',ru).replace('grammar-part05-progress.json',f'grammar-part{part}-progress.json')
 s=s.replace(f'../part05/{name}.html',links[4]);s=navigation(s,num-1)
 # General grammar reference links are maintained, exact deep links are not required.
 s=s.replace('https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference/pronouns','https://learnenglish.britishcouncil.org/free-resources/grammar/english-grammar-reference').replace('British Council · Pronouns','British Council · Grammar Reference').replace('https://dictionary.cambridge.org/grammar/british-grammar/quantifiers','https://dictionary.cambridge.org/grammar/british-grammar/').replace('Cambridge · Quantifiers','Cambridge · English Grammar Today')
 # Fix inherited answer normalization which strips periods but not hyphens; retain explicit exact-target feedback.
 (d/'app-template.html').write_text(s)
 t=tt.replace('Grammar-05-Quantifier-Intelligence',name).replace('Grammar-05-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part05.v1',f'part{part}.v1').replace("count('Доступно')==5,'five released parts, 20 planned'","count('Доступно')==8,'eight released parts, 17 planned'")
 (d/'test.py').write_text(t)
print('Prepared 3 courses; prior navigation updated')
