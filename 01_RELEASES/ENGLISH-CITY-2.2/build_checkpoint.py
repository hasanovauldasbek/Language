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
assert len(Q)==40
(P/'checkpoint.json').write_text(json.dumps(Q,ensure_ascii=False,indent=2))
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
W,H=A4
for key in (False,True):
 fn='English-Levels-01-03-Cumulative-'+('Key-4p' if key else 'Exam-8p')+'.pdf';c=canvas.Canvas(str(P/fn),pagesize=A4);c.setTitle('English cumulative checkpoint')
 size=10 if key else 5
 for start in range(0,len(Q),size):
  c.setFillColor(HexColor('#173D32'));c.rect(0,H-87,W,87,stroke=0,fill=1);c.setFillColor(HexColor('#D3E6DB'));c.setFont('Bold',10);c.drawString(40,H-26,'LINGUA STUDIO / ENGLISH 2.2 / LEVELS 01–03');c.setFillColor(HexColor('#FFFFFF'));c.setFont('Bold',20);c.drawString(40,H-54,'Answer key' if key else 'Cumulative checkpoint');c.setFont('Regular',10);c.drawString(40,H-72,'40 questions · 10 + 10 + 20 · original practice');y=H-110
  def text(t,s=11,b=False,gap=5):
   global y
   font='Bold' if b else 'Regular';c.setFillColor(HexColor('#253B34'));c.setFont(font,s)
   for line in simpleSplit(t,font,s,W-80):c.drawString(40,y,line);y-=s*1.35
   y-=gap
  if start==0:text('Рекомендуемое время: 40 минут. Выберите один ответ. Цель: не менее 80% в каждом уровне. Не является сертифицированным тестом CEFR.' if not key else 'Сверьте ответы после завершения. Уровни: 01 — вопросы 1–10; 02 — 11–20; 03 — 21–40.',10)
  for q in Q[start:start+size]:
   text(f'{q["id"]:02}. [L{q["level"]}] '+q['q'],11,True,2)
   if key:text(chr(65+q['answer'])+'  '+q['options'][q['answer']]+'. '+q['why'],10,False,6)
   else:
    for j,o in enumerate(q['options']):text('   '+chr(65+j)+'.  '+o,11,False,1)
    y-=10
  assert y>47,(fn,start,y);c.setFont('Regular',9);c.drawString(40,27,'CUMULATIVE · '+('KEY' if key else 'TEST'));c.drawRightString(W-40,27,str(start//size+1));c.showPage()
 c.save()
section='''<section id="city-checkpoint" hidden><span class="tag">ENGLISH 2.2 · CUMULATIVE ASSESSMENT</span><h2>Levels 01–03 · 40 independent questions</h2><p>10 вопросов по уровню 01, 10 по уровню 02, 20 по уровню 03. Цель: 80% в каждой группе. Ориентир времени — 40 минут. Это учебная оценка, не экзамен CEFR.</p><p><a href="English-Levels-01-03-Cumulative-Exam-8p.pdf">Печатный тест</a> · <a href="English-Levels-01-03-Cumulative-Key-4p.pdf">Ключи</a></p><p id="c3prior"></p><div id="c3questions"></div><button id="c3grade">Проверить все ответы</button> <button id="c3reset">Начать заново</button><div id="c3result" role="status"></div></section>'''
js=r'''(()=>{const Q=JSON.parse(document.getElementById('c3data').textContent),$=id=>document.getElementById(id),K='lingua.en.city.checkpoint.v22';const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));function score(a){return [1,2,3].map(l=>{const ix=Q.map((q,i)=>q.level===l?i:-1).filter(i=>i>=0);return {l,n:ix.length,correct:ix.filter(i=>a[i]===Q[i].answer).length}})}function render(){let p;try{p=JSON.parse(localStorage.getItem(K))}catch{}$('c3prior').textContent=Array.isArray(p?.answers)&&p.answers.length===40?'Последняя попытка: '+score(p.answers).map(v=>`L${v.l}: ${v.correct}/${v.n}`).join(' · '):'';$('c3questions').innerHTML=Q.map(q=>`<fieldset class="tile" style="margin-bottom:12px"><legend><b>${q.id}. [L${q.level}] ${esc(q.q)}</b></legend>${q.options.map((o,i)=>`<label><input type="radio" name="c3q${q.id}" value="${i}"> ${esc(o)}</label>`).join('')}</fieldset>`).join('');$('c3grade').disabled=false;$('c3result').textContent=''}$('c3grade').onclick=()=>{let r=Q.map(q=>document.querySelector('input[name="c3q'+q.id+'"]:checked'));if(r.some(x=>!x)){$('c3result').textContent='Осталось ответить: '+r.filter(x=>!x).length;return}let a=r.map(x=>+x.value),s=score(a),sum=s.reduce((n,v)=>n+v.correct,0),pass=s.every(v=>v.correct/v.n>=.8);try{localStorage.setItem(K,JSON.stringify({answers:a,date:Date.now()}))}catch{}$('c3result').innerHTML=`<h3>${sum}/40 — ${pass?'Цель достигнута':'Нужно повторение'}</h3>`+s.map(v=>`<p>Уровень ${v.l}: ${v.correct}/${v.n} (${Math.round(100*v.correct/v.n)}%)</p>`).join('')+Q.map((q,i)=>`<p>${q.id}. ${a[i]===q.answer?'Верно':'Повторить L'+q.level+' / Unit '+q.unit+' — '+esc(q.options[q.answer])} · ${esc(q.why)}</p>`).join('');r.forEach(x=>x.closest('fieldset').querySelectorAll('input').forEach(b=>b.disabled=true));$('c3grade').disabled=true};$('c3reset').onclick=render;render()})();'''
(P/'checkpoint.js').write_text(js);(P/'checkpoint.html').write_text(section)
f=P/'English-International-2.2-City.html';s=f.read_text();s=s.replace('<button data-page="city3">','<button data-page="city-checkpoint">Exam · Levels 01–03</button><button data-page="city3">',1);s=s.replace('<section id="city3" hidden>',section+'<section id="city3" hidden>',1);s=s.replace('</body>','<script type="application/json" id="c3data">'+json.dumps(Q,ensure_ascii=False)+'</script><script>'+js+'</script></body>');s=s.replace('Первый том. Второй том доступен в Daily Life 2.1; уровни 3–20 запланированы.','Первый том. Второй и третий тома доступны в Daily Life 2.1 и City & Services 2.2; уровни 4–20 запланированы.');s=s.replace('"cumulative": 600, "status": "переход: прежний том сохранён"','"cumulative": 600, "status": "готов: интегрированный том 03, City & Services 2.2"');f.write_text(s)
