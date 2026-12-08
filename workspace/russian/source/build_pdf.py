from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.utils import simpleSplit
import json, fitz
P=Path(__file__).parent; out=P/'workbooks'; out.mkdir(exist_ok=True)
data=json.loads((P/'curriculum.json').read_text()); W,H=A4; L=43; R=W-43
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Model','DejaVuSerif-Italic.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
INK='#173146'; MUT='#526575'; LINE='#ADB9C4'; FAINT='#D9E0E5'; MODEL='#A2ABB5'

def text(c,x,y,s,size=10,font='Regular',color=INK):
 c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,y,s)
def wrap(c,s,y,size=10,font='Regular',color=INK,width=R-L,leading=None):
 for line in simpleSplit(s,font,size,width):text(c,L,y,line,size,font,color);y-=leading or size*1.45
 return y

def line(c,y,x=L,x2=R,dash=False,col=LINE):
 c.setStrokeColor(HexColor(col));c.setLineWidth(.5);c.setDash(2,3) if dash else c.setDash();c.line(x,y,x2,y);c.setDash()
def guide(c,y,x=L,x2=R):
 line(c,y,x,x2);line(c,y+13,x,x2,True,FAINT);line(c,y-5,x,x2,True,FAINT)
def header(c,x):
 lv,p=x['level'],x['page'];text(c,L,H-32,'LINGUA STUDIO / РУССКИЙ ЯЗЫК',9,'Bold',MUT);c.setFont('Regular',9);c.setFillColor(HexColor(MUT));c.drawRightString(R,H-32,f'{lv:02d} / {p:03d}');line(c,H-43,col=INK)
 text(c,L,H-67,f'Уровень {lv:02d} · {data["levels"][lv-1]}',18,'Bold');return wrap(c,x['title'],H-89,12,'Bold')-3

def footer(c):
 line(c,48,col=INK);text(c,L,34,'Дата: ____________  Самооценка: ___/5  Ошибки: ___  Повтор: ____________',8.5,'Regular',MUT)
 text(c,L,20,'Учебный материал · результаты самооценки не являются официальной аттестацией.',7.2,'Regular',MUT)
def model(c,s,x,y,maxw,size=24,col=INK):
 fs=min(size, size*maxw/max(pdfmetrics.stringWidth(s,'Model',size),1));text(c,x,y,s,fs,'Model',col)

def basic(c,x,y):
 y=wrap(c,x['rule'],y,9.5,color=MUT)-8
 if x['page']<=6:
  model(c,x['example'],L,y, R-L,22);y-=27
 else:
  text(c,L,y,'СЛОВА УРОКА · прочитайте вслух и проверьте значение',8,'Bold',MUT);y-=24
 # 3 columns x 2, ample word size for short examples
 cw=(R-L)/3
 for j,w in enumerate(x['words']):model(c,w,L+(j%3)*cw,y-(j//3)*31,cw-9,24)
 y-=76
 for name in ['ПРАВАЯ РУКА','ЛЕВАЯ РУКА']:
  text(c,L,y,name+'  /  обведите образец, затем напишите слова самостоятельно',8,'Bold',MUT);y-=25
  for j in range(2):
   a='   '.join(x['words'][j*3:j*3+3]);guide(c,y);model(c,a,L+4,y+1,R-L-10,18,MODEL);y-=25
  for j in range(2):guide(c,y);y-=26
  y-=7
 text(c,L,y,'01  САМОДИКТАНТ · закройте образцы, напишите два трудных слова.',8.3,'Bold',MUT);y-=25;guide(c,y);y-=26
 y=wrap(c,'02  КОНТЕКСТ · '+x['task'].split(' Закройте')[0],y,8.3,'Bold',MUT)-10;guide(c,y);y-=25;guide(c,y);y-=25
 text(c,L,y,'03  ИСПРАВЛЕНИЕ · ошибка → правильный вариант → причина.',8.3,'Bold',MUT);y-=20;line(c,y);y-=19
 text(c,L,y,'04  ОТЛОЖЕННАЯ ПРОВЕРКА · завтра: ____  через 3 дня: ____  через 7 дней: ____',8.1,'Bold',MUT)
 assert y>55,(x['page'],y)

def other(c,x,y):
 y=wrap(c,'ПРАВИЛО. '+x['rule'],y,10,'Regular',INK)-8
 y=wrap(c,'ОБРАЗЕЦ. '+x['example'],y,10,'Bold',INK)-8
 if x['case']:y=wrap(c,'УСЛОВИЕ. '+x['case'],y,9.5,color=MUT)-8
 y=wrap(c,'ЗАДАНИЕ. '+x['task'],y,10.2,'Regular',INK)-10
 if x['level']==2:
  model(c,x['answer'],L,y,R-L,30);y-=29
  for name in ['ПРАВАЯ РУКА','ЛЕВАЯ РУКА']:
   text(c,L,y,name,8,'Bold',MUT);y-=23
   guide(c,y);model(c,x['answer'],L+4,y+1,R-L-10,19,MODEL);y-=25
   guide(c,y);y-=27
 text(c,L,y,'САМОСТОЯТЕЛЬНАЯ РАБОТА',8.5,'Bold',MUT);y-=24
 # Leave clear space for the rubric and revision; a long expert report uses additional sheets.
 while y>142:
  line(c,y);y-=19
 y=wrap(c,'КОНТРОЛЬ. '+x['check']+'.',120,9,'Bold',MUT)-3
 text(c,L,y,'Исправление или следующий шаг: _______________________________________________',8.5,'Regular',MUT);y-=16
 if x['level']>=9:text(c,L,y,'Для полного документа используйте дополнительные чистые листы или редактор приложения.',7.8,'Regular',MUT)
 assert y>53,(x['level'],x['page'],y)

for lv,lessons in enumerate(data['lessons'],1):
 path=out/f'RU-Level-{lv:02d}-100p.pdf';c=canvas.Canvas(str(path),pagesize=A4,pageCompression=1);c.setTitle(f'LINGUA STUDIO 5.0 — Русский язык, уровень {lv:02d}');c.setAuthor('LINGUA STUDIO')
 for x in lessons:
  y=header(c,x)
  (basic if lv==1 else other)(c,x,y)
  footer(c);c.showPage()
 c.save()
 with fitz.open(path) as d:assert len(d)==100
 print(path.name,path.stat().st_size)
