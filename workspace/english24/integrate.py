from pathlib import Path
import json,zipfile,re
P=Path(__file__).parent; R=P.parent; f=P/'English-International-2.4-Grammar.html'; s=f.read_text();
assert 'id="grammar-deep"' not in s
with zipfile.ZipFile(R/'ENGLISH-2.3-People-complete.zip') as z:
 ex=z.read('english23/checkpoint.html').decode();js=z.read('english23/checkpoint.js').decode()
for a,b in [('people-checkpoint','grammar-checkpoint'),('c4','c5'),('2.3','2.4'),('01–04','01–05'),('60 questions (40 reused + 20 new)','80 questions (60 reused + 20 new)'),('Первые 40 вопросов сохранены из предыдущего экзамена.','20 по уровню 05. Первые 60 вопросов сохранены из предыдущего экзамена.'),('60 минут','80 минут'),('01-04-Cumulative-Exam-12p','01-05-Cumulative-Exam-16p'),('01-04-Cumulative-Key-6p','01-05-Cumulative-Key-8p')]:ex=ex.replace(a,b)
for a,b in [('c4','c5'),('lingua.en.people.checkpoint.v23','lingua.en.grammar.checkpoint.v24'),('[1,2,3,4]','[1,2,3,4,5]'),('length===60','length===80'),('/60','/80')]:js=js.replace(a,b)
(P/'checkpoint-05.html').write_text(ex);(P/'checkpoint-05.js').write_text(js)
s=s.replace('<nav class="nav" aria-label="Разделы">','<nav class="nav" aria-label="Разделы"><button data-page="grammar-deep">Grammar Intelligence · Deep Lab</button><button data-page="grammar-checkpoint">Exam · Levels 01–05</button>',1)
s=s.replace('<section id="grammar5" hidden>',(P/'deep-lab.html').read_text()+ex+'<section id="grammar5" hidden>',1)
extra='<script id="gdData" type="application/json">'+(P/'grammar-deep.json').read_text().replace('</','<\\/')+'</script><script>'+(P/'deep-lab.js').read_text()+'</script><script id="c5data" type="application/json">'+(P/'checkpoint-05.json').read_text().replace('</','<\\/')+'</script><script>'+js+'</script><script>document.querySelector(\'[data-page="grammar5"]\').click();</script>'
s=s.replace('</body>',extra+'</body>')
# Distinct spelling variants in only new scripts; replace the old borrowed map in source and generated app
for filename in ['grammar.js','grammar-av.js']:
 fp=P/filename; old=fp.read_text(); m=re.search(r'const variants=\{.*?\};const match=',old); assert m
 variants={'honour':['honor'],'litre':['liter'],'practise':['practice'],'enquiry':['inquiry'],'enquiry form':['inquiry form'],'on Monday':['Monday'],'by Friday':['Friday'],'at eleven':['11','at 11'],'Wednesday morning':['on Wednesday morning'],'a litre':['one litre','1 litre','a liter'],'three':['3'],'fifteen':['15'],'twenty':['20'],'thirty':['30'],'six':['6'],'ten':['10'],'an engineer':['engineer'],'the engineer':['engineer','an engineer'],'temperature':['the temperature'],'a helmet':['helmet'],'a laptop':['laptop'],'one hour':['an hour','1 hour'],'two hours':['2 hours'],'the exact date':['exact date'],'the process':['process']}
 new=old[:m.start()]+ 'const variants='+json.dumps(variants,ensure_ascii=False)+';const match='+old[m.end():];s=s.replace(old,new,1);fp.write_text(new)
# previous PDFs, exact archive copies
with zipfile.ZipFile(R/'ENGLISH-2.3-People-complete.zip') as z:
 for n in z.namelist():
  if n.startswith('english23/') and n.endswith('.pdf'):
   target=P/Path(n).name
   if not target.exists():target.write_bytes(z.read(n))
f.write_text(s)
links=set(re.findall(r'href="([^"<>]+\.pdf)"',s)); print('Missing PDF links:',[n for n in links if not (P/n).exists()]);assert all((P/n).exists() for n in links)
