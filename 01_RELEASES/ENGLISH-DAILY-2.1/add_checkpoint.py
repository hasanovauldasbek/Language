from pathlib import Path
import json,re,fitz
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent;Q=[]
for i,l in enumerate((P/'checkpoint.txt').read_text().splitlines()):
 a=l.split('|');Q.append(dict(id=i+1,unit=i//2+1,q=a[0],options=a[1:4],answer=int(a[4]),why=a[5]))
assert len(Q)==20 and all(0<=q['answer']<3 for q in Q)
(P/'checkpoint.json').write_text(json.dumps(Q,ensure_ascii=False,indent=2))
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
W,H=A4
def frame(c,title,p):
 c.setFillColor(HexColor('#173D32'));c.rect(0,H-90,W,90,fill=1,stroke=0);c.setFillColor(HexColor('#FFFFFF'));c.setFont('Bold',20);c.drawString(40,H-52,title);c.setFont('Regular',10);c.drawString(40,H-71,'ENGLISH 2.1  /  DAILY LIFE  /  INDEPENDENT CHECKPOINT');c.setStrokeColor(HexColor('#CDDAD2'));c.line(40,42,W-40,42);c.setFillColor(HexColor('#59736A'));c.setFont('Regular',9);c.drawString(40,27,'LINGUA STUDIO · Author-created A1 practice');c.drawRightString(W-40,27,str(p))
def text(c,s,y,size=11,b=False):
 c.setFillColor(HexColor('#253B34'));font='Bold' if b else 'Regular';c.setFont(font,size)
 for ln in simpleSplit(s,font,size,W-80):c.drawString(40,y,ln);y-=size*1.4
 return y
c=canvas.Canvas(str(P/'English-Level-02-Checkpoint-4p.pdf'),pagesize=A4)
for i in range(4):
 frame(c,'Final checkpoint',i+1);y=text(c,'Выберите один вариант. Не открывайте ключ до окончания теста.',H-120,11);y-=15
 for q in Q[i*5:i*5+5]:
  y=text(c,f'{q["id"]:02}. {q["q"]}',y,12,True)-5
  for j,o in enumerate(q['options']):y=text(c,f'   {"ABC"[j]}.  {o}',y,11)-3
  y-=18
 assert y>55;c.showPage()
c.save();c=canvas.Canvas(str(P/'English-Level-02-Checkpoint-Key-2p.pdf'),pagesize=A4)
for i in range(2):
 frame(c,'Checkpoint — answer key',i+1);y=H-115
 for q in Q[i*10:i*10+10]:
  y=text(c,f'{q["id"]:02}. {"ABC"[q["answer"]]}  {q["options"][q["answer"]]}',y,11,True)-2;y=text(c,q['why'],y,10)-12
 assert y>50;c.showPage()
c.save()
# Build isolated checkpoint section; auto grade only submitted answers, profile saved on submit.
html='''<section id="daily-checkpoint" hidden><span class="tag">LEVEL 02 / FINAL CHECKPOINT</span><h2>Итоговый контроль · 20 новых заданий</h2><p>Выполните без подсказок. Это учебная проверка, не сертификация CEFR. Устная и письменная речь проверяются отдельно.</p><p><a href="English-Level-02-Checkpoint-4p.pdf">Распечатать тест</a> · <a href="English-Level-02-Checkpoint-Key-2p.pdf">Ключи</a></p><div id="dcquestions"></div><button id="dcgrade">Проверить все ответы</button> <button id="dcreset" class="alt">Новая попытка</button><div id="dcresult" role="status"></div></section>'''
js='''(()=>{const Q=JSON.parse(document.getElementById('dcdata').textContent),$=id=>document.getElementById(id),key='lingua.en.daily.checkpoint.v21';const esc=s=>String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));let previous=null;try{let p=JSON.parse(localStorage.getItem(key));if(p&&Array.isArray(p.answers)&&p.answers.length===20&&p.answers.every(a=>Number.isInteger(a)&&a>=0&&a<3))previous=p}catch{}function render(){ $('dcquestions').innerHTML=Q.map(q=>`<fieldset class="tile" style="margin-bottom:12px"><legend><b>${q.id}. ${esc(q.q)}</b></legend>${q.options.map((o,i)=>`<label><input type="radio" name="dc${q.id}" value="${i}"> ${esc(o)}</label>`).join('')}</fieldset>`).join('');$('dcresult').textContent=previous?'Последняя завершённая попытка: '+Q.filter((q,i)=>previous.answers[i]===q.answer).length+'/20':''} $('dcgrade').onclick=()=>{const a=Q.map(q=>document.querySelector('input[name="dc'+q.id+'"]:checked'));if(a.some(x=>!x)){$('dcresult').textContent='Ответьте на все 20 вопросов. Осталось '+a.filter(x=>!x).length;return}const answers=a.map(x=>+x.value),score=Q.filter((q,i)=>answers[i]===q.answer).length;previous={answers};try{localStorage.setItem(key,JSON.stringify(previous))}catch{}$('dcresult').innerHTML=`<h3>${score}/20 · ${score*5}%</h3><p>${score>=16?'Целевой результат достигнут.':'Повторите отмеченные темы.'}</p>`+Q.map((q,i)=>`<p>${q.id}. ${answers[i]===q.answer?'Верно':'Повторите урок '+q.unit+' · '+esc(q.options[q.answer])} — ${esc(q.why)}</p>`).join('');document.querySelectorAll('#dcquestions input').forEach(x=>x.disabled=true);$('dcgrade').disabled=true};$('dcreset').onclick=()=>{$('dcgrade').disabled=false;render()};render()})();'''
(P/'checkpoint.js').write_text(js);(P/'checkpoint.html').write_text(html)
f=P/'English-International-2.1-Daily-Life.html';s=f.read_text();s=s.replace('<button data-page="daily2">Daily Life 2.1</button>','<button data-page="daily2">Daily Life 2.1</button><button data-page="daily-checkpoint">Final checkpoint</button>',1).replace('<section id="daily2" hidden>',html+'<section id="daily2" hidden>',1)
s=s.replace('Первый том. Для остальных 19 уровней сохранён план.','Первый том. Второй том доступен в Daily Life 2.1; уровни 3–20 запланированы.',1)
m=re.search(r'<script type="application/json" id="data">(.*?)</script>',s,re.S);d=json.loads(m.group(1));d['levels'][0]['status']='готов: интегрированный том 01, Foundation 2.0';d['levels'][1]['status']='готов: интегрированный том 02, Daily Life 2.1';s=s[:m.start(1)]+json.dumps(d,ensure_ascii=False).replace('</','<\\/')+s[m.end(1):]
s=s.replace('100 страниц (план)</p>','100 страниц (${l.id<=2?\'готово\':\'план\'})</p>',1)
s=s.replace('</body>','<script id="dcdata" type="application/json">'+json.dumps(Q,ensure_ascii=False)+'</script><script>'+js+'</script></body>');f.write_text(s)
for fn,n in [('English-Level-02-Checkpoint-4p.pdf',4),('English-Level-02-Checkpoint-Key-2p.pdf',2)]:
 d=fitz.open(P/fn);assert len(d)==n
 for pg in d:
  for b in pg.get_text('dict')['blocks']:
   for l in b.get('lines',[]):assert 0<=l['bbox'][0]<=l['bbox'][2]<=pg.rect.width and 0<=l['bbox'][1]<=l['bbox'][3]<=pg.rect.height
 d[0].get_pixmap(matrix=fitz.Matrix(1.25,1.25)).save(P/(fn[:-4]+'-01.png'))
print('Checkpoint 20 questions; 6 pages verified')
