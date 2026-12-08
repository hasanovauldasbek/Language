from pathlib import Path
import json,csv,re,html,zipfile
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent; R=P.parent; U=json.loads((P/'units.json').read_text());W,H=A4
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
Q=[]
for i,g in enumerate((P/'grammar-bank.txt').read_text().strip().split('---'),1):
 for j,l in enumerate(g.strip().splitlines(),1):
  q,a,b,c,ans,why=l.split('|');Q.append(dict(id=f'g{i:02d}{j:02d}',unit=i,q=q,options=[a,b,c],answer=int(ans),why=why))
C=[]
for i,l in enumerate((P/'corrections.txt').read_text().splitlines(),1):
 a,b,c,d,e,f,t=l.split('|');C.append(dict(unit=i,items=[dict(wrong=a,correct=b,why=c),dict(wrong=d,correct=e,why=f)],transfer=t))
T=[]
for i,l in enumerate((P/'contrasts.txt').read_text().splitlines(),1):
 a=l.split('|');assert len(a)==8;T.append([a[j:j+2] for j in range(0,8,2)])
assert len(Q)==60 and len(C)==len(T)==10
G=[dict(id=u['id'],title=u['grammar'],rule=u['rule'],contrasts=T[i],questions=[q for q in Q if q['unit']==i+1],correction=C[i]['items'],transfer=C[i]['transfer']) for i,u in enumerate(U)]
(P/'grammar-deep.json').write_text(json.dumps(G,ensure_ascii=False,indent=2))
with zipfile.ZipFile(R/'ENGLISH-2.3-People-complete.zip') as z:E=json.loads(z.read('english23/checkpoint.json'))
for l in (P/'exam-new.txt').read_text().splitlines():
 u,q,a,b,c,ans,why=l.split('|');E.append(dict(id=len(E)+1,level=5,unit=int(u),q=q,options=[a,b,c],answer=int(ans),why=why))
assert len(E)==80
(P/'checkpoint-05.json').write_text(json.dumps(E,ensure_ascii=False,indent=2))
class Book:
 def __init__(self,name,sub):self.c=canvas.Canvas(str(P/name),pagesize=A4);self.c.setTitle(sub);self.sub=sub;self.page=0
 def start(self,label,title,subtitle=''):
  self.page+=1;c=self.c;c.setFillColor(HexColor('#173D32'));c.rect(0,H-96,W,96,fill=1,stroke=0);c.setFillColor(HexColor('#D3E6DB'));c.setFont('Bold',9);c.drawString(40,H-25,'LINGUA STUDIO  /  ENGLISH 2.4  /  '+label);c.setFillColor(HexColor('#FFFFFF'));c.setFont('Bold',20);c.drawString(40,H-55,title);c.setFont('Regular',10);c.drawString(40,H-77,subtitle);self.y=H-123
 def text(self,t,size=11,bold=False,color='#253B34',space=8):
  font='Bold' if bold else 'Regular';self.c.setFillColor(HexColor(color));self.c.setFont(font,size)
  for ln in simpleSplit(t,font,size,W-80):self.c.drawString(40,self.y,ln);self.y-=size*1.38
  self.y-=space
 def label(self,t):self.text(t,10,True,'#39785F',5)
 def lines(self,n=3,gap=23):
  self.c.setStrokeColor(HexColor('#CDDAD2'));self.c.setLineWidth(.6)
  for _ in range(n):self.y-=gap;self.c.line(40,self.y,W-40,self.y)
  self.y-=12
 def end(self):
  assert self.y>50,(self.page,self.y);c=self.c;c.setStrokeColor(HexColor('#CDDAD2'));c.line(40,42,W-40,42);c.setFont('Regular',8);c.setFillColor(HexColor('#59736A'));c.drawString(40,27,self.sub);c.drawRightString(W-40,27,f'{self.page:03d}');c.showPage()
 def save(self):self.c.save()
b=Book('English-Level-05-Grammar-Lab-40p.pdf','GRAMMAR INTELLIGENCE · Practice workbook');k=Book('English-Level-05-Grammar-Lab-Key-10p.pdf','GRAMMAR INTELLIGENCE · Answer key')
for g in G:
 u=g['id']; label=f'GRAMMAR LAB / UNIT {u:02d}'
 b.start(label,'01 / Understand the contrast',g['title']);b.label('КАК ВЫБРАТЬ ФОРМУ');b.text(g['rule'],12)
 for i,(a,d) in enumerate(g['contrasts'],1):b.label(f'КОНТРАСТ {i}');b.text(a,13,True);b.text(d,11)
 b.label('ОБЪЯСНИТЕ СВОИМИ СЛОВАМИ');b.lines(3);b.end()
 b.start(label,'02 / Choose and explain',g['title']);b.text('Выберите вариант. Напишите короткое объяснение, почему другие варианты не подходят.',11)
 for i,q in enumerate(g['questions'],1):
  b.text(f'{i}. '+q['q'],11,True,space=3);b.text('   '.join(f'{chr(65+j)}. {o}' for j,o in enumerate(q['options'])),10,space=1);b.lines(1,12)
 b.end()
 b.start(label,'03 / Error clinic',g['title']);b.text('Найдите ошибку. Перепишите предложение. Назовите правило. Сравните с ключом только после выполнения.',11)
 for i,c in enumerate(g['correction'],1):
  b.label(f'CASE {i}');b.text(c['wrong'],14,True);b.label('Исправленный вариант');b.lines(3);b.label('Почему?');b.lines(3)
 b.label('НОВЫЙ ПРИМЕР');b.text('Придумайте аналогичную ошибку и исправьте её.');b.lines(3);b.end()
 b.start(label,'04 / Transfer & revise',g['title']);b.label('САМОСТОЯТЕЛЬНАЯ СИТУАЦИЯ');b.text(g['transfer'],14,True);b.label('FIRST DRAFT');b.lines(7,20);b.label('ПРОВЕРКА');b.text('Проверьте форму, смысл, согласование и порядок слов. Объясните одно изменение.');b.lines(3,20);b.label('FINAL DRAFT');b.lines(6,20);b.end()
 k.start(label,'Answer key & explanations',g['title']);k.label('CHOOSE AND EXPLAIN')
 for i,q in enumerate(g['questions'],1):k.text(f'{i}. {chr(65+q["answer"])} — {q["options"][q["answer"]]}. {q["why"]}',11)
 k.label('ERROR CLINIC')
 for c in g['correction']:k.text(c['correct'],12,True,space=2);k.text(c['why'],11)
 k.label('TRANSFER RUBRIC');k.text('Самопроверка 0–2 балла за каждый критерий: соответствие задаче, целевая грамматика, ясность, самостоятельная редактура. 0 — отсутствует, 1 — частично, 2 — уверенно. Свободные ответы могут отличаться от образцов.');k.end()
b.save();k.save()
b=Book('English-Levels-01-05-Cumulative-Exam-16p.pdf','CUMULATIVE ASSESSMENT · Levels 01–05');k=Book('English-Levels-01-05-Cumulative-Key-8p.pdf','CUMULATIVE ASSESSMENT · Answer key')
for i in range(0,80,5):
 b.start('ASSESSMENT','Cumulative checkpoint',f'Questions {i+1}–{i+5} · No answers on this page')
 b.text('Выберите один ответ. Целевой результат — не менее 80% в каждой группе уровней.',10)
 for q in E[i:i+5]:b.text(f'{q["id"]}. [L{q["level"]}] {q["q"]}',12,True,space=4);b.text('    '.join(f'{chr(65+j)}. {o}' for j,o in enumerate(q['options'])),11);b.lines(1,16)
 b.end()
for i in range(0,80,10):
 k.start('ASSESSMENT','Answers & explanations',f'Questions {i+1}–{i+10}')
 for q in E[i:i+10]:k.text(f'{q["id"]}. {chr(65+q["answer"])} — {q["options"][q["answer"]]}. {q["why"]}',11)
 k.end()
b.save();k.save()
# combined ledger
with (P/'Vocabulary-Ledger-1000.csv').open('w',encoding='utf-8-sig',newline='') as f:
 old=list(csv.DictReader(zipfile.ZipFile(R/'ENGLISH-2.3-People-complete.zip').read('english23/Vocabulary-Ledger-800.csv').decode('utf-8-sig').splitlines()));w=csv.DictWriter(f,fieldnames=list(old[0]));w.writeheader();w.writerows(old);new=[dict(level=5,unit=u['id'],id=x['id'],word=x['en'],kind='multiword' if ' ' in x['en'] else 'single-token',meaning_ru=x['ru'],example=x['example']) for u in U for x in u['words']];assert len({r['word'].lower() for r in old+new})==1000;w.writerows(new)
print('Grammar: 60 choice items, 20 error cases, 10 transfers; cumulative:',len(E),'ledger:',len(old+new))
