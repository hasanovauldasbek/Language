from pathlib import Path
import re,json
P=Path(__file__).parent
names=['Sentence Foundation','Noun Intelligence','Article Intelligence','Pronoun Intelligence','Quantifier Intelligence','Adjective Intelligence','Adverb Intelligence','Preposition Intelligence','Present Intelligence','Past Intelligence','Future Intelligence','Perfect Intelligence','Tense Integration','Verb Intelligence','Modal Intelligence','Question Intelligence','Passive Intelligence','Conditional Intelligence','Reported Speech','Infinitive & Gerund','Clause Intelligence','Complex Sentence','Advanced Grammar','Professional Grammar','Academic & IELTS Grammar']
prereq=[[],[1],[2],[1],[2,3],[2],[1,6],[2],[1,7],[9],[9,10],[9,10,11],[9,10,11,12],[9,10,12],[14],[1,9,14,15],[12,14,15],[10,11,12,15],[10,12,16],[14],[4,16,20],[21,7,8],[18,20,21,22],[17,19,22,23],[13,22,23,24]]
mods={}; courses=[]; labs=[]
for n,title in enumerate(names,1):
 d=P/f'part{n:02}';f=next(d.glob('Grand*.html')) if n==1 else next(d.glob('Grammar*.html'));s=f.read_text(encoding='utf-8'); units=json.loads(re.search(r'<script id="course"[^>]*>(.*?)</script>',s,re.S)[1]); key=re.search(r"K='(lingua\.[^']+)'",s)[1]; id=f'{n:02}'
 # Fix stale copy only in integrated module; never change historical HTML.
 s=re.sub(r'Части 01[–-]\d+ доступны через общий каталог\. Остальные запланированы\.', 'Все 25 частей реализованы.',s)
 s=s.replace('render();})();</script>',"window.__openUnit=(n,view)=>{unit=Number(n)||1;go(view==='review'?'Повторение ошибок':'Уроки')};render();})();</script>")
 assert '__openUnit' in s
 mods[id]=s; courses.append(dict(id=id,title=title,path=f.relative_to(P).as_posix(),key=key,prereq=[f'{x:02}' for x in prereq[n-1]],pdf=next(d.glob('*-100p.pdf')).relative_to(P).as_posix(),answers=next(d.glob('*-20p.pdf')).relative_to(P).as_posix(),units=[dict(n=u['n'],title=u['ru'],practice=[q['id'] for q in u['questions'] if q['typ']!='X'],exam=[q for q in u['questions'] if q['typ']=='X']) for u in units]))
for id,title,file,key,kind,count in [('tense','Visual Tense Laboratory','TENSE-LAB.html','lingua.grammar.tense.2410.v1','tense',12),('construction','Construction Intelligence Lab','CONSTRUCTION-LAB.html','lingua.grandgrammar.constructionlab.v1','construction',72),('transform','Transformation Intelligence Lab','TRANSFORMATION-LAB.html','lingua.grammar.transform.247.v1','transformation-247',30),('cohesion','Cohesion Intelligence Lab','COHESION-LAB.html','lingua.grammar.cohesion.248.v1','cohesion-248',30),('mastery','Mastery Intelligence Lab','MASTERY-LAB.html','lingua.grammar.mastery.249.v1','mastery-249',30),('capstone','Capstone Writing Studio','CAPSTONE-WRITING.html','lingua.grammar.capstone.249.v1','capstone-249',3)]:
 s=(P/file).read_text(encoding='utf-8')
 if id=='tense':
  s=s.replace('score+=Number(ok);',f"score+=Number(ok);try{{let records=JSON.parse(localStorage.getItem('{key}')||'{{}}');let old=records[qidx];records[qidx]={{first:old?old.first:ok,last:ok,attempts:(old?.attempts||0)+1}};localStorage.setItem('{key}',JSON.stringify(records))}}catch(e){{}};")
  assert key in s
 mods[id]=s;labs.append(dict(id=id,title=title,path=file,key=key,kind=kind,count=count))
cat={'courses':courses,'labs':labs}; (P/'unified-catalog.json').write_text(json.dumps(cat,ensure_ascii=False,indent=2),encoding='utf-8',newline='\n')
def safe(obj):return json.dumps(obj,ensure_ascii=False,separators=(',',':')).replace('<','\\u003c').replace('>','\\u003e').replace('&','\\u0026')
html=(P/'unified-template.html').read_text(encoding='utf-8').replace('__CATALOG__',safe(cat)).replace('__MODULES__',safe(mods)).replace('__JS__',(P/'unified.js').read_text(encoding='utf-8'));(P/'UNIFIED-GRAMMAR-2.4.10.html').write_text(html,encoding='utf-8',newline='\n')
print('Unified HTML',len(html.encode()),'bytes; modules',len(mods),'units',sum(len(c['units']) for c in courses))
