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
navy='#193849';teal='#176653';gray='#546773';line='#b3c4cb';light='#eaf2ee';page=0
c=canvas.Canvas(str(P/'English-Level-04-100p.pdf'),pagesize=A4);c.setTitle('LINGUA STUDIO / English 1.3 / Level 04 / Word Families & Collocations');c.setAuthor('LINGUA STUDIO')
def text(x,y,t,size=10,font='r',color=navy):
 assert y<H-12,(page,y,t);assert pdfmetrics.stringWidth(str(t),font,size)<=W-x-32,(page,t)
 c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,str(t))
def para(t,y,size=10,font='r',color=navy,x=44,w=W-88):
 for s in simpleSplit(t,font,size,w):text(x,y,s,size,font,color);y+=size*1.42
 return y
def rule(y,x=44,x2=W-44,color=line):c.setStrokeColor(HexColor(color));c.setLineWidth(.55);c.line(x,H-y,x2,H-y)
def lines(y,n,gap=25):
 for i in range(n):rule(y+i*gap)
 return y+n*gap
def sec(t,y):text(44,y,t,12,'b',teal);return y+21
def head(l,k,title,sub):
 global page;page+=1
 text(44,33,'LINGUA STUDIO  /  ENGLISH ACADEMY',10,'b',teal);text(44,52,f'LEVEL 04  /  {l["id"]}  /  {k} OF 5',9,color=gray)
 y=para(title,85,21,'b');para(sub,y+2,10,color=gray);rule(137,color=teal);rule(H-40);text(44,H-25,'DATE: ____________________   |   WORD FAMILY & COLLOCATION LAB',8,color=gray);text(W-91,H-25,f'{page:03}/100',9,'b',gray)
def end(y):assert y<=H-48,(page,y);c.showPage()
for li,l in enumerate(D['lessons']):
 head(l,1,l['title'],l['ru']+'  /  01 Learn')
 y=sec('Rule / Понимание',160);y=para(l['rule'],y,10.5)+13
 for i,w in enumerate(l['items'],1):
  y=para(f'{i:02}  {w["en"]}  —  {w["ru"]}',y,11,'b');y=para(w['example'],y+1,10);y=para(w['why'],y,8.5,color=gray);rule(y-3);y+=14
 end(y)
 head(l,2,'Recall & context','02 / Вспомните выражение и примените его в предложении.')
 y=sec('A. Воспроизведение по памяти',160);y=para('Закройте первую страницу. Напишите изучаемый английский вариант. Синонимы могут быть верными по смыслу, но здесь проверяется целевая конструкция.',y,10)+12
 for i,w in enumerate(l['items'],1):
  y=para(f'{i:02}. {w["ru"]}',y,10);rule(y+5);y+=20
 y=sec('B. Восстановите контекст',y+2);y=para('Для каждой строки используйте выражение с тем же номером из части A.',y,9)+7
 for i,w in enumerate(l['items'],1):
  gap=w["gap"].replace("________","_"*max(12,min(36,len(w["en"])+5)));y=para(f'{i:02}. {gap}',y,10);y+=9
 end(y)
 head(l,3,'Handwriting & fluency','03 / Напишите образцы обеими руками. Точность важнее скорости.')
 y=sec('Прописи: обведите светлый образец, затем напишите сами',160)
 for w in l['items'][:4]:
  text(44,y,w['en'],18,'b');y+=22
  for hand in ['Правая','Левая']:
   text(44,y,hand,9,color=gray);text(111,y,w['en'],14,color='#a7b4bb');rule(y+3,109);rule(y+20,109);y+=38
  y+=5
 y=para('Остальные четыре выражения: используйте свободный лист. Оцените ровность, форму букв и интервалы. Наклонные или печатные образцы не являются связной каллиграфией.',y+4,9,color=gray);end(y)
 head(l,4,'Writing & revision','04 / Перенос знаний в новую ситуацию')
 y=sec('Самостоятельная работа',160);y=para(l['task'],y,11,'b')+12;y=para('Используйте не менее четырёх целевых выражений. Сначала составьте план из трёх пунктов. Не придумывайте факты: если данных нет, обозначьте предположение.',y,10)+16
 y=sec('План / Outline',y);y=lines(y+8,3,22)+15;y=sec('Первый вариант / Draft',y);y=lines(y+8,6,22)+13;y=sec('Улучшенный вариант / Revision',y);y=lines(y+8,6,22)+8
 end(y)
 head(l,5,'Review & transfer','05 / Ключи, контроль понимания, отложенное повторение')
 y=sec('Ключи к странице 2',160)
 for i,w in enumerate(l['items'],1):y=para(f'{i:02}. {w["en"]}',y,10,'b')+2
 y=sec('Модель текста / Откройте после самостоятельной попытки',y+10);y=para(l['model'],y,11)+12
 y=sec('Feynman / Объясните своими словами',y);y=para('Почему здесь нужны именно эти формы и сочетания? Объясните два примера новичку. Придумайте свой пример, отличающийся от образца.',y,10)+7;y=lines(y+10,3,20)+10
 y=sec('Независимая мини-проверка',y);y=para('Выберите вариант. Ключи в отдельном диагностическом файле или в приложении.',y,9)+8
 for q in D['diagnostic'][li*2:li*2+2]:y=para(q['q']+'   ('+' / '.join(q['options'])+')',y,10)+5
 y=sec('Самопроверка',y+10);y=para('Проверено: форма слова / естественное сочетание / порядок слов / грамматика / смысл. Повторите через 1, 3, 7, 14 и 30 дней.',y,9);end(y)
c.save();assert page==100
