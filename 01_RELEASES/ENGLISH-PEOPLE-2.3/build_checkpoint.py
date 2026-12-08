from pathlib import Path
import json, re, html
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent; Q=[]
for i,l in enumerate((P/'checkpoint.txt').read_text().splitlines(),1):
 lev,u,q,a,b,c,ans,why=l.split('|');Q.append(dict(id=i,level=int(lev),unit=int(u),q=q,options=[a,b,c],answer=int(ans),why=why))
assert len(Q)==60
(P/'checkpoint.json').write_text(json.dumps(Q,ensure_ascii=False,indent=2))
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
W,H=A4
for key in (False,True):
 fn='English-Levels-01-04-Cumulative-'+('Key-6p' if key else 'Exam-12p')+'.pdf';c=canvas.Canvas(str(P/fn),pagesize=A4);c.setTitle('English cumulative checkpoint')
 size=10 if key else 5
 for start in range(0,len(Q),size):
  c.setFillColor(HexColor('#173D32'));c.rect(0,H-87,W,87,stroke=0,fill=1);c.setFillColor(HexColor('#D3E6DB'));c.setFont('Bold',10);c.drawString(40,H-26,'LINGUA STUDIO / ENGLISH 2.3 / LEVELS 01–04');c.setFillColor(HexColor('#FFFFFF'));c.setFont('Bold',20);c.drawString(40,H-54,'Answer key' if key else 'Cumulative checkpoint');c.setFont('Regular',10);c.drawString(40,H-72,'60 questions · 10 + 10 + 20 + 20 · original practice');y=H-110
  def text(t,s=11,b=False,gap=5):
   global y
   font='Bold' if b else 'Regular';c.setFillColor(HexColor('#253B34'));c.setFont(font,s)
   for line in simpleSplit(t,font,s,W-80):c.drawString(40,y,line);y-=s*1.35
   y-=gap
  if start==0:text('Рекомендуемое время: 60 минут. Выберите один ответ. Цель: не менее 80% в каждом уровне. Не является сертифицированным тестом CEFR.' if not key else 'Сверьте ответы после завершения. Уровни: 01 — вопросы 1–10; 02 — 11–20; 03 — 21–40; 04 — 41–60.',10)
  for q in Q[start:start+size]:
   text(f'{q["id"]:02}. [L{q["level"]}] '+q['q'],11,True,2)
   if key:text(chr(65+q['answer'])+'  '+q['options'][q['answer']]+'. '+q['why'],10,False,6)
   else:
    for j,o in enumerate(q['options']):text('   '+chr(65+j)+'.  '+o,11,False,1)
    y-=10
  assert y>47,(fn,start,y);c.setFont('Regular',9);c.drawString(40,27,'CUMULATIVE · '+('KEY' if key else 'TEST'));c.drawRightString(W-40,27,str(start//size+1));c.showPage()
 c.save()
section='''<section id="people-checkpoint" hidden><span class="tag">ENGLISH 2.3 · CUMULATIVE ASSESSMENT</span><h2>Levels 01–04 · 60 questions (40 reused + 20 new)</h2><p>10 вопросов по уровню 01, 10 по уровню 02, 20 по уровню 03, 20 по уровню 04. Первые 40 вопросов сохранены из предыдущего экзамена. Цель: 80% в каждой группе. Ориентир времени — 60 минут. Это учебная оценка, не экзамен CEFR.</p><p><a href="English-Levels-01-04-Cumulative-Exam-12p.pdf">Печатный тест</a> · <a href="English-Levels-01-04-Cumulative-Key-6p.pdf">Ключи</a></p><p id="c4prior"></p><div id="c4questions"></div><button id="c4grade">Проверить все ответы</button> <button id="c4reset">Начать заново</button><div id="c4result" role="status"></div></section>'''
js=r'''(()=>{const Q=JSON.parse(document.getElementById('c4data').textContent),$=id=>document.getElementById(id),K='lingua.en.people.checkpoint.v23';const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));function score(a){return [1,2,3,4].map(l=>{const ix=Q.map((q,i)=>q.level===l?i:-1).filter(i=>i>=0);return {l,n:ix.length,correct:ix.filter(i=>a[i]===Q[i].answer).length}})}function render(){let p;try{p=JSON.parse(localStorage.getItem(K))}catch{}$('c4prior').textContent=Array.isArray(p?.answers)&&p.answers.length===60?'Последняя попытка: '+score(p.answers).map(v=>`L${v.l}: ${v.correct}/${v.n}`).join(' · '):'';$('c4questions').innerHTML=Q.map(q=>`<fieldset class="tile" style="margin-bottom:12px"><legend><b>${q.id}. [L${q.level}] ${esc(q.q)}</b></legend>${q.options.map((o,i)=>`<label><input type="radio" name="c4q${q.id}" value="${i}"> ${esc(o)}</label>`).join('')}</fieldset>`).join('');$('c4grade').disabled=false;$('c4result').textContent=''}$('c4grade').onclick=()=>{let r=Q.map(q=>document.querySelector('input[name="c4q'+q.id+'"]:checked'));if(r.some(x=>!x)){$('c4result').textContent='Осталось ответить: '+r.filter(x=>!x).length;return}let a=r.map(x=>+x.value),s=score(a),sum=s.reduce((n,v)=>n+v.correct,0),pass=s.every(v=>v.correct/v.n>=.8);try{localStorage.setItem(K,JSON.stringify({answers:a,date:Date.now()}))}catch{}$('c4result').innerHTML=`<h3>${sum}/60 — ${pass?'Цель достигнута':'Нужно повторение'}</h3>`+s.map(v=>`<p>Уровень ${v.l}: ${v.correct}/${v.n} (${Math.round(100*v.correct/v.n)}%)</p>`).join('')+Q.map((q,i)=>`<p>${q.id}. ${a[i]===q.answer?'Верно':'Повторить L'+q.level+' / Unit '+q.unit+' — '+esc(q.options[q.answer])} · ${esc(q.why)}</p>`).join('');r.forEach(x=>x.closest('fieldset').querySelectorAll('input').forEach(b=>b.disabled=true));$('c4grade').disabled=true};$('c4reset').onclick=render;render()})();'''
(P/'checkpoint.js').write_text(js);(P/'checkpoint.html').write_text(section)
f=P/'English-International-2.3-People.html';s=f.read_text();s=s.replace('<button data-page="people4">','<button data-page="people-checkpoint">Exam · Levels 01–04</button><button data-page="people4">',1);s=s.replace('<section id="people4" hidden>',section+'<section id="people4" hidden>',1);s=s.replace('</body>','<script type="application/json" id="c4data">'+json.dumps(Q,ensure_ascii=False)+'</script><script>'+js+'</script></body>');s=s.replace('Первый том. Второй том доступен в Daily Life 2.1; уровни 3–20 запланированы.','Первый том. Второй и третий тома доступны в Daily Life 2.1 и City & Services 2.2; уровни 4–20 запланированы.');s=s.replace('"cumulative": 600, "status": "переход: прежний том сохранён"','"cumulative": 600, "status": "готов: интегрированный том 03, City & Services 2.2"');f.write_text(s)
