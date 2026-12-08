from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent;D=json.loads((P/'level4.json').read_text());W,H=A4
for n,f in [('r','DejaVuSans.ttf'),('b','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
navy='#193849';teal='#176653';gray='#546773';line='#b3c4cb';page=0
c=canvas.Canvas(str(P/'English-Level-04-Error-Clinic-20p.pdf'),pagesize=A4);c.setTitle('Level 04 / Error Clinic & Handwriting Extension');c.setAuthor('LINGUA STUDIO')
def t(x,y,s,n=10,f='r',col=navy):
 assert pdfmetrics.stringWidth(s,f,n)<W-x-30,(page,s);assert y<H-12
 c.setFont(f,n);c.setFillColor(HexColor(col));c.drawString(x,H-y,s)
def para(s,y,n=10,f='r',col=navy):
 for a in simpleSplit(s,f,n,W-88):t(44,y,a,n,f,col);y+=n*1.42
 return y
def rule(y,x=44):c.setStrokeColor(HexColor(line));c.setLineWidth(.55);c.line(x,H-y,W-44,H-y)
for l,q in zip(D['lessons'],D['clinic']):
 page+=1;t(44,33,'LINGUA STUDIO  /  ENGLISH ACADEMY',10,'b',teal);t(44,53,f'LEVEL 04  /  EXTENSION  /  {l["id"]}',9,col=gray);t(44,84,'Error Clinic & Handwriting',23,'b');para(l['ru'],108,10,col=gray);rule(137)
 y=160;t(44,y,'01  /  Исправьте целевую конструкцию',12,'b',teal);y=para('Сохраните смысл исходного предложения. Найдите ошибку, перепишите предложение и объясните правило. Ключи находятся в отдельном файле.',y+21,10)+8;y=para(q['q'],y,13,'b')+8;rule(y+10);rule(y+32);y+=56;t(44,y,'02  /  Объясните правило своими словами',12,'b',teal);rule(y+24);rule(y+46);y+=73
 t(44,y,'03  /  Дополнительные прописи',12,'b',teal);y+=22
 for i in l['items'][4:]:
  t(44,y,i['en'],14,'b');y+=20
  for hand in ['Правая','Левая']:
   t(44,y,hand,8,col=gray);t(112,y,i['en'],11,col='#a7b4bb');rule(y+3,110);y+=24
  y+=6
 y=para('Сначала обведите образец. Затем напишите самостоятельно на свободной части строки. Сравните точность и разборчивость обеих рук.',y+5,9,col=gray);assert y<H-43,(page,y)
 rule(H-40);t(44,H-25,'DATE: ____________________  |  ERROR CLINIC',8,col=gray);t(W-88,H-25,f'{page:02}/20',9,'b',gray);c.showPage()
c.save();assert page==20
