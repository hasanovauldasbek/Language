from pathlib import Path
import re,json
P=Path(__file__).resolve().parent
parts=['Sentence Foundation','Noun Intelligence','Article Intelligence','Pronoun Intelligence','Quantifier Intelligence','Adjective Intelligence','Adverb Intelligence','Preposition Intelligence','Present Intelligence','Past Intelligence','Future Intelligence','Perfect Intelligence','Tense Integration']
names=['Grand-Grammar-Academy-2.4.1']+[f'Grammar-{i:02}-{t.replace(" ","-")}' for i,t in enumerate(parts[1:],2)]
links=[f'../part{i:02}/{n}.html' for i,n in enumerate(names,1)]
base=P/'part08';bt=(base/'build.py').read_text();at=(base/'app-template.html').read_text();tt=(base/'test.py').read_text()
def navigation(s,i):
 s=s.replace('2.4.4','2.4.5').replace('START-1.15.html','START-1.16.html').replace('Части 01–08 доступны в общем комплекте; части 09–25 запланированы.','Части 01–13 доступны в общем комплекте; части 14–25 запланированы.').replace('Части 01–08 реализованы. Остальные в плане.','Части 01–13 реализованы. Остальные в плане.').replace("i<8?'Доступно':'План'","i<13?'Доступно':'План'")
 s,n=re.subn(r"i===\d+\?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<8\?'<p>100 страниц · 10 уроков</p><a href=\"'\+\[[^\]]+\]\[i\]\+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц \(план\)</p>'",lambda m:f"i==={i}?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<13?'<p>100 страниц · 10 уроков</p><a href=\"'+{json.dumps(links)}[i]+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц (план)</p>'",s)
 assert n==1,(i,n)
 return s
for i,name in enumerate(names[:8]):
 p=P/f'part{i+1:02}'/(name+'.html');p.write_text(navigation(p.read_text(),i))
 d=p.parent
 if (d/'app-template.html').exists(): (d/'app-template.html').write_text(navigation((d/'app-template.html').read_text(),i))
 if (d/'test.py').exists(): (d/'test.py').write_text((d/'test.py').read_text().replace("count('Доступно')==8,'eight released parts, 17 planned'","count('Доступно')==13,'thirteen released parts, 12 planned'"))
 if (d/'test-results.txt').exists(): (d/'test-results.txt').rename(d/'historical-test-results-2.4.4.txt')
# Controlled finite clause transformation on simple independent clauses. Manual target models remain in all exercises.
vm={}
for row in '''check checks checked;work works worked;meet meets met;leave leaves left;review reviews reviewed;close closes closed;start starts started;write writes wrote;send sends sent;read reads;print prints printed;call calls called;receive receives received;arrive arrives arrived;visit visits visited;open opens opened;need needs needed;take takes took;use uses used;live lives lived;know knows knew;record records recorded;manage manages managed;ask asks asked;explain explains explained;speak speaks spoke;approve approves approved;book books booked;invite invites invited;buy buys bought;go goes went;see sees saw;find finds found;make makes made;finish finishes finished;prepare prepares prepared;move moves moved;travel travels travelled;walk walks walked;study studies studied;test tests tested;show shows showed;rise rises rose;fall falls fell;complete completes completed;correct corrects corrected;handle handles handled;discuss discusses discussed;collect collects collected;begin begins began;end ends ended;expect expects expected;hope hopes hoped;believe believes believed;contain contains contained;measure measures measured;help helps helped;plan plans planned'''.split(';'):
 w=row.split();vm[w[0]]=(w[0],'do');vm[w[1]]=(w[0],'does');
 if len(w)>2:vm[w[2]]=(w[0],'did')
auxs=['am','is','are','was','were','has','have','had','will','may','might','can']
def transform(s,kind):
 if not s.endswith('.') or any(x in s for x in [',',';','?','!']):return None
 words=s[:-1].split();matches=[i for i,w in enumerate(words[1:],1) if w in auxs or w in vm]
 if not matches:return None
 i=matches[0];subj=' '.join(words[:i]);v=words[i];rest=' '.join(words[i+1:]);
 if i>6 or subj.split()[0].lower() in ['when','while','before','after','by','at','if','today','yesterday','last','now','this','tomorrow','according','look'] or not rest:return None
 if any(w=='not' or "n't" in w for w in words):return None
 # subject must not end in a frequency adverb, nor contain a second verb; use only clear structures.
 if subj.split()[-1] in ['usually','often','rarely','normally','always','never','just','already','then']:return None
 if v in ['have','has','had'] and rest.startswith(('a ','an ','the ','two ','three ','four ','five ','more ')):return None
 lower=subj if subj=='I' or subj.split()[0] not in ['We','They','She','He','You','The','Our','My','Her','His','Their','It','There','Two','Three','One'] else subj[0].lower()+subj[1:]
 if v in auxs:
  a=f'{subj} {v} not {rest}.' if kind=='negative' else f'{v.capitalize()} {lower} {rest}?'
 else:
  b,d=vm[v];a=f'{subj} {d} not {b} {rest}.' if kind=='negative' else f'{d.capitalize()} {lower} {b} {rest}?'
 return ('Сделайте отрицание без сокращений: ' if kind=='negative' else 'Сделайте общий вопрос: ')+s,a,'Сохраните время; вспомогательный глагол выражает вопрос или отрицание.'
for num,ru in [(9,'Настоящие времена'),(10,'Прошедшие времена'),(11,'Будущие конструкции'),(12,'Система Perfect'),(13,'Интеграция времён')]:
 part=f'{num:02}';name=names[num-1];title=parts[num-1];d=P/f'part{part}';d.mkdir(exist_ok=True)
 source=(P/f'topics{part}.txt').read_text();(d/'content.txt').write_text(source);out=[]
 for ch in re.split(r'(?m)^# ',source)[1:]:
  rows=ch.strip().splitlines();out.append('# '+rows[0]);fs=[];exam=[];rd=[];ls=[];rq=[];lq=[];openwork=[]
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
   elif t in ('S','W'):openwork.append(line)
   else:raise ValueError(line)
  assert (len(fs),len(exam),len(rd),len(rq),len(ls),len(lq),len(openwork))==(5,3,4,3,3,3,2),(num,rows[0])
  for q,a,w,g,b,e in fs[:3]:out.append('C|'+'|'.join((g,b,w)))
  for q,a,w,g,b,e in fs[:3]:
   g=re.sub(r'\s*\([^)]*\)\s*$','',g);ws=g.split();cut=max(1,len(ws)//2);out.append('V|'+' '.join(ws[:cut])+'|'+' '.join(ws[cut:])+'|'+w)
  for q,a,w,g,b,e in fs:out.append('F|'+'|'.join((q,a,w)))
  for j,s in enumerate(rd,1):out.append(f'B|{s}|Восстановите предложение {j} из текста урока. Сначала прочитайте текст на странице 06.')
  used=set()
  for j,kind in enumerate(['negative','question','negative','question']):
   result=None
   for ix,s in enumerate(rd+ls):
    if ix in used:continue
    r=transform(s,kind)
    if r:used.add(ix);result=r;break
   if not result:
    q,a,w,g,b,e=fs[j];good=re.sub(r'\s*\([^)]*\)\s*$','',g);result=('Перепишите целиком, исправив выделенную форму: '+e,good,w)
   out.append('T|'+'|'.join(result))
  for q,a,w,g,b,e in fs[:3]:out.append(f'E|{e} — замените только форму в скобках.|{a}|{w}')
  out.append('READ|'+rdtitle+'|'+' '.join(rd))
  for q,a,w in rq:out.append('RQ|'+'|'.join((q,a,w)))
  out.append('L|'+' '.join(ls))
  for q,a,w in lq:out.append('LQ|'+'|'.join((q,a,w)))
  out.extend(openwork)
  for q,a,w,g,b,e in exam:out.append('X|'+'|'.join((q,a,w)))
 (d/'units.txt').write_text('\n'.join(out)+'\n')
 b=bt.replace('PART 08',f'PART {part}').replace('Grammar-08-Preposition-Intelligence',name).replace('Grammar-08-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('PREPOSITION INTELLIGENCE',title.upper()).replace("k.p(q['id']+'  '+q['a']+' — '+q['why'],9.1,after=4)","k.p(q['id']+'  '+q['a']+' — '+q['why'],8.9,after=3)").replace("[b.question(q,3) for q in Q('T')]","[b.question(q,2) for q in Q('T')]").replace("[b.question(q,3) for q in Q('B')]","[b.question(q,2) for q in Q('B')]")
 (d/'build.py').write_text(b)
 s=at.replace('Part 08 · Preposition Intelligence',f'Part {part} · {title}').replace('Grammar-08-Preposition-Intelligence',name).replace('Grammar-08-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part08.v1',f'part{part}.v1').replace("part:'08'",f"part:'{part}'").replace("x.part==='08'",f"x.part==='{part}'").replace('Активная часть 08',f'Активная часть {part}').replace('Предлоги',ru).replace('grammar-part08-progress.json',f'grammar-part{part}-progress.json')
 s=navigation(s,num-1).replace('<h3>Визуальные модели</h3>','<p><a href="../TENSE-LAB.html">Открыть интерактивные временные шкалы (общий комплект)</a></p><h3>Визуальные модели</h3>')
 s=s.replace('return norm(s)===norm(q.a)};',"if(['RQ','LQ'].includes(q.typ)){let x=norm(s),a=norm(q.a);if(x===a)return true;if(['yes','no'].includes(a))return x===a||x.startsWith(a+' ')||x.startsWith(a+',');return x.replace(/^(a|an|the) /,'')===a.replace(/^(a|an|the) /,'')}return norm(s)===norm(q.a)};")
 (d/'app-template.html').write_text(s)
 t=tt.replace('Grammar-08-Preposition-Intelligence',name).replace('Grammar-08-Answer-Key-20p.pdf',f'Grammar-{part}-Answer-Key-20p.pdf').replace('part08.v1',f'part{part}.v1').replace("count('Доступно')==8,'eight released parts, 17 planned'","count('Доступно')==13,'thirteen released parts, 12 planned'")
 (d/'test.py').write_text(t)
print('Prepared five courses and navigation')
