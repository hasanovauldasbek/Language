from pathlib import Path
import re,json,csv
P=Path(__file__).parent
lessons=[]
for line in (P/'lessons.txt').read_text().splitlines():
 if not line.strip():continue
 if line.startswith('#'):
  title,ru,rule,task,model=line[1:].split('|');lessons.append(dict(id=f'L4-{len(lessons)+1:02}',title=title,ru=ru,rule=rule,task=task,model=model,items=[]));continue
 en,ru,marked,why=line.strip().split('|');l=lessons[-1];m=re.search(r'\[([^]]+)\]',marked);assert m and m[1].lower()==en.lower();l['items'].append(dict(id=f'{l["id"]}-{len(l["items"])+1:02}',en=en,ru=ru,example=marked.replace('[','').replace(']',''),gap=marked[:m.start()]+'________'+marked[m.end():],why=why))
assert len(lessons)==20 and all(len(l['items'])==8 for l in lessons)
diag=[]
for i,line in enumerate((P/'diagnostic.txt').read_text().splitlines()):
 q,a,b=line.split('|');diag.append(dict(id=f'D4-{i+1:02}',lesson=i//2,q=q,a=a,options=[a,b] if i%3==0 else [b,a]))
assert len(diag)==40
clinic=[]
for i,line in enumerate((P/'clinic.txt').read_text().splitlines()):
 q,a,why=line.split('|');clinic.append(dict(id=f'C4-{i+1:02}',lesson=i,q=q,a=a,why=why))
assert len(clinic)==20
(P/'level4.json').write_text(json.dumps(dict(lessons=lessons,diagnostic=diag,clinic=clinic),ensure_ascii=False,indent=2))
with (P/'Phrase-Bank-160.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['id','topic','english','russian','example','usage_note']);w.writerows([i['id'],l['title'],i['en'],i['ru'],i['example'],i['why']] for l in lessons for i in l['items'])
print(len(lessons),sum(len(l['items']) for l in lessons),len(diag))
