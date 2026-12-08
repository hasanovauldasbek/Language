from pathlib import Path
import json,fitz,textwrap
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
P=Path(__file__).parent;U=json.loads((P/'av-data.json').read_text())['units'];W,H=A4
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
G=HexColor('#173B31'); M=HexColor('#597267'); L=HexColor('#D4E0D9'); I=HexColor('#20382F')
def line(c,s,y,size=11,b=False,x=40):
 c.setFont('Bold' if b else 'Regular',size);c.setFillColor(I);c.drawString(x,y,s);return y-size-6
def wrap(c,s,y,size=11,b=False,x=40,width=515):
 font='Bold' if b else 'Regular';row=''
 for w in s.split():
  t=(row+' '+w).strip()
  if pdfmetrics.stringWidth(t,font,size)>width and row:y=line(c,row,y,size,b,x);row=w
  else:row=t
 if row:y=line(c,row,y,size,b,x)
 return y

def frame(c,u,kind,p):
 c.setFillColor(G);c.rect(0,H-116,W,116,fill=1,stroke=0);c.setFillColor(HexColor('#D2E3DA'));c.setFont('Regular',10);c.drawString(40,H-32,'LINGUA STUDIO  /  ENGLISH 2.4  /  AUDIO & SPEECH');c.setFont('Bold',22);c.setFillColor(HexColor('#FFFFFF'));c.drawString(40,H-66,kind);c.setFont('Regular',13);c.drawString(40,H-91,f'UNIT {u["id"]:02}  •  {u["title"]}');c.setStrokeColor(L);c.line(40,42,W-40,42);c.setFillColor(M);c.setFont('Regular',9);c.drawString(40,26,'Everyday Grammar Level 05  •  A1–A2 practice  •  Author-created material');c.drawRightString(W-40,26,f'{p:02}');return H-145

def rules(c,y,n,spacing=25):
 c.setStrokeColor(L)
 for _ in range(n):c.line(40,y,W-40,y);y-=spacing
 return y
c=canvas.Canvas(str(P/'English-Level-05-AV-Practice-30p.pdf'),pagesize=A4);k=canvas.Canvas(str(P/'English-Level-05-AV-Key-10p.pdf'),pagesize=A4)
for u in U:
 n=u['id']; y=frame(c,u,'01  Listening',3*n-2);y=wrap(c,'Откройте Audio · Level 05 → Listening → Unit '+str(n)+'. Слушайте диалог без текста. Первый раз — общий смысл, второй — детали. При необходимости уменьшите скорость.',y);y-=12;y=line(c,'A. Main idea / Главная мысль',y,12,True);y=rules(c,y-10,2);y-=8;y=line(c,'B. Listen for details / Детали',y,12,True)
 for q,a in u['questions']:y=wrap(c,q,y,12,True);y=rules(c,y-7,1,30);y-=13
 y=line(c,'C. Shadowing / Повторение за голосом',y,12,True);y=wrap(c,'После проверки откройте текст диалога. Повторите каждую реплику дважды. Запишите два выражения, которые сможете использовать сами.',y);rules(c,y-10,4);c.showPage()
 y=frame(c,u,'02  Speaking',3*n-1);y=wrap(c,u['prompt'],y,15,True);y=wrap(c,'Подготовка: 20 секунд. Ответ: 30–60 секунд. Запишите первую попытку в Speaking, прослушайте её, затем произнесите улучшенный вариант.',y);y-=12;y=line(c,'A. Plan / Ключевые слова',y,12,True);y=rules(c,y-10,3);y=line(c,'B. First attempt / Что удалось сказать?',y-12,12,True);y=rules(c,y-10,4);y=line(c,'C. Improved version / Исправленный вариант',y-12,12,True);y=rules(c,y-10,5);y=wrap(c,'Самопроверка: ответ по теме; понятная речь; полный смысл; исправление после прослушивания.',y-12,10);c.showPage()
 y=frame(c,u,'03  Spelling',3*n);y=wrap(c,'Откройте Spelling → Unit '+str(n)+'. Прослушайте каждое слово, напишите его в строке, затем проверьте в приложении. Если нужно, откройте смысловую подсказку. Правильные ответы находятся в отдельной книге ключей.',y);y-=14
 for i,w in enumerate(u['words']):
  col=i//10;row=i%10;x=40+col*265;yy=y-row*38;c.setFillColor(M);c.setFont('Regular',10);c.drawString(x,yy,f'{i+1:02}');c.setStrokeColor(L);c.line(x+25,yy-3,x+248,yy-3)
 y-=395;y=line(c,'Работа над ошибками',y,12,True);y=wrap(c,'Выберите три трудных слова. Напишите каждое правильно, затем повторите без образца завтра.',y);rules(c,y-10,3);c.showPage()
 y=frame(k,u,'Answer key & transcript',n);y=line(k,'Listening transcript',y,12,True)
 for i,s in enumerate(u['lines']):y=wrap(k,('A: ' if i%2==0 else 'B: ')+s,y)
 y-=8;y=line(k,'Listening answers',y,12,True)
 for i,(q,a) in enumerate(u['questions']):y=wrap(k,f'{i+1}. {a}',y)
 y-=10;y=line(k,'Spelling answers',y,12,True)
 for i,w in enumerate(u['words']):
  col=i//10;row=i%10;x=40+col*265;yy=y-row*19;line(k,f'{i+1:02}. {w["en"]} — {w["ru"]}',yy,10,x=x)
 y-=201;wrap(k,'Speaking: свободный ответ. Оценивайте соответствие теме, понятность, полноту и самостоятельное исправление. Это не экзаменационный балл IELTS.',y,11);k.showPage()
c.save();k.save()
for fn,n in [('English-Level-05-AV-Practice-30p.pdf',30),('English-Level-05-AV-Key-10p.pdf',10)]:
 d=fitz.open(P/fn);assert len(d)==n
 for page in d:
  for b in page.get_text('dict')['blocks']:
   for l in b.get('lines',[]):assert l['bbox'][0]>=0 and l['bbox'][1]>=0 and l['bbox'][2]<=page.rect.width and l['bbox'][3]<=page.rect.height,(fn,page.number,l)
 for j in ([0,1,2,29] if n==30 else [0,9]):d[j].get_pixmap(matrix=fitz.Matrix(1.2,1.2)).save(P/(fn[:-4]+f'-{j+1:02}.png'))
print('40 PDF pages checked')
