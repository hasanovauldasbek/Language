from pathlib import Path
import json,csv, re, hashlib, shutil
P=Path(__file__).parent
source=Path('/opt/pyvenv/lib/python3.13/site-packages/textblob/en/en-spelling.txt')
counts={}
for line in source.read_text().splitlines():
 if not line or line.startswith(';'):continue
 w,n=line.split();counts[w]=int(n)
ranking=sorted(counts.items(),key=lambda x:(-x[1],x[0]))
ranks={w:i for i,(w,n) in enumerate(ranking,1)}
ranked=[{'word':w,'count':n,'rank':i} for i,(w,n) in enumerate(ranking[:10000],1)]
with (P/'Frequency-10000.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.DictWriter(f,fieldnames=['rank','word','count']);wr.writeheader();wr.writerows(ranked)
shutil.copyfile('/opt/pyvenv/lib/python3.13/site-packages/textblob-0.19.0.dist-info/LICENSE',P/'TextBlob-LICENSE.txt')
lessons=[]
for line in (P/'lessons.txt').read_text().splitlines():
 if line.startswith('#'):
  id,title,ru,rule,task,feynman,model=line[1:].split('|');l={'id':'L03-'+id,'title':title,'ru':ru,'rule':rule,'task':task,'feynman':feynman,'model':model,'words':[]};lessons.append(l)
 elif line.strip():
  w,ru,gap=line.split('|');w=w.strip();gap=re.sub(r'\s+([.,?!])',r'\1',gap);assert gap.count('___')==1
  l['words'].append({'id':f"{l['id']}-W{len(l['words'])+1:02}",'en':w,'ru':ru,'gap':gap,'example':gap.replace('___',w.capitalize() if gap.startswith('___') else w),'rank':ranks.get(w),'count':counts.get(w)})
assert len(lessons)==20 and all(len(l['words'])==10 for l in lessons)
assert len({w['en'] for l in lessons for w in l['words']})==200
# Independent transfer prompts; exact target is given by an English context and a Russian sense cue.
# Each target is intentionally keyed to the course's spelling, not a claim that synonyms are wrong English.
raw='''01|get|получать|We usually ___ a reply within two days.
02|team|команда|The ___ meets every Monday.
03|before|до|Please call me ___ five o’clock.
04|understand|понимать|I do not ___ the instructions yet.
05|decide|решать|We need to ___ between these two options.
06|different|различный|The two departments have ___ needs.
07|tell|сообщать кому-либо|Please ___ the manager about the change.
08|task|задание|Each worker has a specific ___ .
09|information|информация|The website provides ___ about the service.
10|deadline|крайний срок|We missed the ___ for the application.
11|average|средний|The ___ waiting time is ten minutes.
12|reduce|сокращать|We hope to ___ the number of errors.
13|compare|сравнивать|We should ___ this year’s figures with last year’s.
14|evidence|доказательства|The researchers found no ___ for the claim.
15|although|хотя|___ the budget is small, the project can continue.
16|attach|прикреплять|Please ___ a copy of your ID to the application.
17|requirement|требование|This safety ___ applies to all users.
18|budget|бюджет|The project is within its ___ .
19|responsibility|ответственность|The final decision is your ___ .
20|summary|краткое изложение|The director asked for a one-page ___ .'''
diag=[]
for line in raw.splitlines():
 i,w,ru,gap=line.split('|');gap=re.sub(r'\s+([.,?!])',r'\1',gap);diag.append({'id':'D-C'+i,'lesson':'L03-'+i,'skill':'context','a':w,'q':gap+'  ('+ru+'; первая буква '+w[0]+')'})
# New receptive items, no answers shown until the end; distractors are from different lessons or same semantic field.
raw2='''01|keep|хранить|приносить|создавать|забывать
03|early|рано|поздно|после|неделя
04|remember|помнить|объяснять|читать|выбирать
07|hear|слышать|рассказывать|спрашивать|писать
08|employee|сотрудник|руководитель|отдел|совещание
10|progress|прогресс|срок|ошибка|правило
12|delay|задержка|решение|причина|результат
14|source|источник|мнение|вывод|утверждение
18|benefit|польза|стоимость|бюджет|деньги
20|priority|приоритет|вариант|воздействие|краткое изложение'''
for i,line in enumerate(raw2.splitlines()):
 lid,w,a,*other=line.split('|');opts=[a]+other;k=i%4;opts=opts[k:]+opts[:k];diag.append({'id':'D-R'+lid,'lesson':'L03-'+lid,'skill':'meaning','a':a,'q':'Выберите изучаемое значение: '+w,'options':opts})
C={'source':{'name':'TextBlob en-spelling.txt (0.19.0)','url':'https://github.com/sloria/TextBlob/blob/dev/src/textblob/en/en-spelling.txt','sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'ranking':'descending count; alphabetical ties; word forms, not lemmas','sourceEntries':len(counts),'sumCounts':sum(counts.values())},'lessons':lessons,'diagnostic':diag,'frequency':ranked}
(P/'level3.json').write_text(json.dumps(C,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
with (P/'Active-Vocabulary-200.csv').open('w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f);wr.writerow(['lesson','word','ru','example','corpus_rank','corpus_count']);wr.writerows([l['id'],w['en'],w['ru'],w['example'],w['rank'],w['count']] for l in lessons for w in l['words'])
print('source',len(counts),'tokens',sum(counts.values()),'course in top 10000',sum(1 for l in lessons for w in l['words'] if w['rank'] and w['rank']<=10000),'diagnostic',len(diag))
