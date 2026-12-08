from pathlib import Path
import re,json
P=Path(__file__).resolve().parent
parts=['Sentence Foundation','Noun Intelligence','Article Intelligence','Pronoun Intelligence','Quantifier Intelligence','Adjective Intelligence','Adverb Intelligence','Preposition Intelligence','Present Intelligence','Past Intelligence','Future Intelligence','Perfect Intelligence','Tense Integration','Verb Intelligence','Modal Intelligence','Question Intelligence','Passive Intelligence','Conditional Intelligence','Reported Speech','Infinitive & Gerund','Clause Intelligence','Complex Sentence','Advanced Grammar','Professional Grammar','Academic & IELTS Grammar']
names=['Grand-Grammar-Academy-2.4.1']+[f'Grammar-{i:02}-{t.replace(" ","-")}' for i,t in enumerate(parts[1:],2)]
links=[f'../part{i:02}/{n}.html' for i,n in enumerate(names,1)]
base=P/'part22';bt=(base/'build.py').read_text();at=(base/'app-template.html').read_text();tt=(base/'test.py').read_text()
def navigation(s,i):
 s=s.replace('2.4.8','2.4.9').replace('START-1.19.html','START-1.20.html').replace('Части 01–22 доступны в общем комплекте; части 23–25 запланированы.','Все 25 частей доступны в общем комплекте.').replace('Части 01–22 реализованы. Остальные в плане.','Все 25 частей реализованы.').replace("i<22?'Доступно':'План'","i<25?'Доступно':'План'")
 s,n=re.subn(r"i===\d+\?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<22\?'<p>100 страниц · 10 уроков</p><a href=\"'\+\[[^\]]+\]\[i\]\+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц \(план\)</p>'",lambda m:f"i==={i}?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<25?'<p>100 страниц · 10 уроков</p><a href=\"'+{json.dumps(links)}[i]+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц (план)</p>'",s)
 assert n==1,(i,n)
 return s
for i,name in enumerate(names[:22]):
 p=P/f'part{i+1:02}'/(name+'.html');p.write_text(navigation(p.read_text(),i));d=p.parent
 if (d/'app-template.html').exists(): (d/'app-template.html').write_text(navigation((d/'app-template.html').read_text(),i))
 if (d/'test.py').exists(): (d/'test.py').write_text((d/'test.py').read_text().replace("count('Доступно')==22,'twenty-two released parts, 3 planned'","count('Доступно')==25,'all 25 parts released'"))
 if (d/'test-results.txt').exists(): (d/'test-results.txt').rename(d/'historical-test-results-2.4.8.txt')
for num,ru in [(23,'Продвинутая грамматика'),(24,'Профессиональная грамматика'),(25,'Академическая и IELTS-грамматика')]:
 part=f'{num:02}';name=names[num-1];title=parts[num-1];d=P/f'part{part}';d.mkdir(exist_ok=True)
 source=(P/f'topics{part}.txt').read_text();(d/'content.txt').write_text(source);out=[]
 for ch in re.split(r'(?m)^# ',source)[1:]:
  rows=ch.strip().splitlines();out.append('# '+rows[0]);fs=[];exam=[];rd=[];ls=[];rq=[];lq=[];openwork=[];ts=[]
  for line in rows[1:]:
   t,*v=line.split('|')
   if t=='R':out.append(line)
   elif t in ('F','X'):
    sent,why=v;m=re.search(r'\[([^\]]+)/([^\]]+)\]',sent);assert m,(num,line)
    a,b=m.groups();group=fs if t=='F' else exam;prompt=sent[:m.start()]+'___'+sent[m.end():]+' ('+('/'.join([a,b] if len(group)%2==0 else [b,a]))+')'
    good=sent[:m.start()]+a+sent[m.end():];bad=sent[:m.start()]+b+sent[m.end():]
    group.append((prompt,a,why,good,bad,sent[:m.start()]+'['+b+']'+sent[m.end():]))
   elif t=='READ':rdtitle,s,q,a=v;rd.append(s);rq.append((q,a,'Ответ по первому предложению текста.'))
   elif t=='R2':s,q,a=v;rd.append(s);rq.append((q,a,f'Ответ по предложению {len(rd)} текста.'))
   elif t=='R4':rd.append(v[0])
   elif t in ('L','L2'):s,q,a=v;ls.append(s);lq.append((q,a,f'Ответ по предложению {len(ls)} аудио.'))
   elif t=='T':assert len(v)==3;ts.append(line)
   elif t in ('S','W'):openwork.append(line)
   else:raise ValueError(line)
  assert (len(fs),len(exam),len(rd),len(rq),len(ls),len(lq),len(openwork),len(ts))==(5,3,4,3,3,3,2,4),(num,rows[0])
  for q,a,w,g,b,e in fs[:3]:out.append('C|'+'|'.join((g,b,w)))
  for q,a,w,g,b,e in fs[:3]:
   g=re.sub(r'\s*\([^)]*\)\s*$','',g);ws=g.split();cut=max(1,len(ws)//2);out.append('V|'+' '.join(ws[:cut])+'|'+' '.join(ws[cut:])+'|'+w)
  for q,a,w,g,b,e in fs:out.append('F|'+'|'.join((q,a,w)))
  for j,s in enumerate(rd,1):out.append(f'B|{s}|Восстановите предложение {j} из текста урока. Сначала прочитайте текст на странице 06.')
  out.extend(ts)
  for q,a,w,g,b,e in fs[:3]:out.append(f'E|{e} — замените только форму в скобках.|{a}|{w}')
  out.append('READ|'+rdtitle+'|'+' '.join(rd))
  for q,a,w in rq:out.append('RQ|'+'|'.join((q,a,w)))
  out.append('L|'+' '.join(ls))
  for q,a,w in lq:out.append('LQ|'+'|'.join((q,a,w)))
  out.extend(openwork)
  for q,a,w,g,b,e in exam:out.append('X|'+'|'.join((q,a,w)))
 (d/'units.txt').write_text('\n'.join(out)+'\n')
 b=bt.replace('PART 22',f'PART {part}').replace('Grammar-22-Complex-Sentence',name).replace('Grammar-22-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('COMPLEX SENTENCE',title.upper())
 (d/'build.py').write_text(b)
 s=at.replace('Part 22 · Complex Sentence',f'Part {part} · {title}').replace('Grammar-22-Complex-Sentence',name).replace('Grammar-22-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part22.v1',f'part{part}.v1').replace("part:'22'",f"part:'{part}'").replace("x.part==='22'",f"x.part==='{part}'").replace('Активная часть 22',f'Активная часть {part}').replace('Сложные предложения',ru).replace('grammar-part22-progress.json',f'grammar-part{part}-progress.json')
 s=navigation(s,num-1)
 (d/'app-template.html').write_text(s)
 t=tt.replace('Grammar-22-Complex-Sentence',name).replace('Grammar-22-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part22.v1',f'part{part}.v1').replace("count('Доступно')==22,'twenty-two released parts, 3 planned'","count('Доступно')==25,'all 25 parts released'")
 (d/'test.py').write_text(t)
print('Prepared three courses and navigation')
