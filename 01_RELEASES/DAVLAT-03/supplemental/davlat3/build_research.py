from pathlib import Path
import json,sys,html
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.colors import HexColor
P=Path(__file__).resolve().parent
sys.path.insert(0,str(P/'previous/source'))
from translit import cyr,exceptions
exceptions.update({'foiz':'фоиз','foizga':'фоизга','foizi':'фоизи','reyestr':'реестр','reyestri':'реестри','reyestrini':'реестрини','reyestrga':'реестрга','annotatsiya':'аннотация','monitoring':'мониторинг','metodologiya':'методология','standartlashtirish':'стандартлаштириш','abzas':'абзац'})
R=[]
for i,l in enumerate((P/'research.txt').read_text().splitlines(),1):
 d=dict(zip(['title','ru','model','task'],l.split('|')));R.append({'id':i,'lot':d,'cyr':{k:v if k=='ru' else cyr(v) for k,v in d.items()}})
assert len(R)==20
(P/'research.json').write_text(json.dumps(R,ensure_ascii=False,indent=2))
for n,f in [('N','DejaVuSans.ttf'),('B','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
W,H=A4
for script,tag in [('lot','LOT'),('cyr','CYR')]:
 c=canvas.Canvas(str(P/f'Davlat-PRO-3-{tag}-Research-20p.pdf'),pagesize=A4)
 def text(s,y,size=12,bold=False,color='#192C2B'):
  p=Paragraph(html.escape(s),ParagraphStyle('x',fontName='B' if bold else 'N',fontSize=size,leading=size*1.5,textColor=HexColor(color)));_,h=p.wrap(W-88,1000);p.drawOn(c,44,y-h);return y-h-12
 for a in R:
  d=a[script];i=a['id'];c.setFillColor(HexColor('#235B49'));c.rect(0,H-11,W,11,fill=1,stroke=0);c.setFont('B',10);c.drawString(44,H-38,'DAVLAT PRO / RESEARCH LAB');c.drawRightString(W-44,H-38,f'{tag}  |  40 / {i:02d}');y=text(d['title'],H-66,22,True,'#235B49');y=text(d['ru']+' • учебный отчёт / раздел '+str(i),y,10,True);y=text('Образец формулировки (условные данные)',y,12,True,'#235B49');y=text(d['model'],y,12);y=text('Самостоятельная работа',y,12,True,'#235B49');y=text(d['task'],y,12);y=text('Мой вариант: источники, аргументы, расчёты и ограничения',y,10,True);c.setStrokeColor(HexColor('#CBD6D1'))
  while y>66:c.line(44,y,W-44,y);y-=21
  c.setFont('N',9);c.setFillColor(HexColor('#5C6C69'));c.drawString(44,28,'Учебный практикум • не диссертация и не официальный документ');c.drawRightString(W-44,28,f'{i:02d}/20');c.showPage()
 c.save()
