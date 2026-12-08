from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent; D=json.loads((P/'level3.json').read_text()); W,H=A4
for n,f in [('r','DejaVuSans.ttf'),('b','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
navy='#193849';teal='#176653';gray='#546773';line='#bac8cd';light='#eaf2ee'; page=0
c=canvas.Canvas(str(P/'English-Level-03-100p.pdf'),pagesize=A4);c.setTitle('LINGUA STUDIO / English 1.2 / Level 03 / Vocabulary Intelligence');c.setAuthor('LINGUA STUDIO')
def text(x,y,t,size=10,font='r',color=navy):
 assert y<H-12,(page,y,t);assert pdfmetrics.stringWidth(str(t),font,size)<=W-x-30,(page,t)
 c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,str(t))
def para(t,y,size=10,font='r',color=navy,x=44,w=W-88):
 for s in simpleSplit(t,font,size,w):text(x,y,s,size,font,color);y+=size*1.46
 return y
def rect(x,y,w,h,color):c.setFillColor(HexColor(color));c.rect(x,H-y-h,w,h,fill=1,stroke=0)
def rule(y,x=44,x2=W-44,color=line):c.setStrokeColor(HexColor(color));c.setLineWidth(.55);c.line(x,H-y,x2,H-y)
def lines(y,n,gap=26):
 for i in range(n):rule(y+i*gap)
 return y+n*gap
def head(l,k,title,sub):
 global page;page+=1
 text(44,33,'LINGUA STUDIO   /   ENGLISH ACADEMY',10,'b',teal);text(44,52,f'LEVEL 03  /  {l["id"]}  /  {k} OF 5',9,color=gray)
 y=para(title,86,23,'b');para(sub,y+3,10,color=gray);rule(137,color=teal);rule(H-40);text(44,H-25,'DATE: ____________________  |  VOCABULARY INTELLIGENCE',8,color=gray);text(W-91,H-25,f'{page:03}/100',9,'b',gray)
def sec(t,y):text(44,y,t,12,'b',teal);return y+21
def end(y):assert y<=H-48,(page,y);c.showPage()
for l in D['lessons']:
 head(l,1,l['title'],l['ru']+'  •  01 / Learn')
 y=sec('Understand / Понимание',161);y=para(l['rule'],y,11)+11
 rect(44,y-12,W-88,21,light);text(51,y+2,'WORD',8,'b',teal);text(170,y+2,'MEANING',8,'b',teal);text(380,y+2,'RANK*',8,'b',teal);y+=27
 for w in l['words']:
  text(51,y,w['en'],12,'b');text(170,y,w['ru'],9);text(380,y, str(w['rank'] or '—'),9,color=gray)
  y=para(w['example'],y+14,9,x=51,w=W-100);rule(y+2);y+=15
 y=para('* Ранг словоформы в TextBlob: не официальный рейтинг современного английского. «—» означает отсутствие формы в источнике.',y+3,8,color=gray)
 y=sec('Model / Прочитайте целиком',y+9);y=para(l['model'],y,11,'b');end(y)
 head(l,2,'Recall & spelling','02 / Retrieve  •  Закройте предыдущую страницу. Вспомните английские слова.')
 y=sec('A. Активное воспроизведение',161);y=para('Впишите именно изученный английский вариант. Синонимы могут быть верны по смыслу; сверьтесь со словарём урока.',y,10)+16
 for i,w in enumerate(l['words'],1):
  text(44,y,f'{i:02}. {w["ru"]}',11);rule(y+4,265);y+=30
 y=sec('B. Исправление правописания',y+8);y=para('Выберите три слова, в которых допустили ошибки. Закройте правильный вариант, напишите слово заново и проверьте.',y,11)+13
 y=lines(y+10,4,29);end(y)
 head(l,3,'Context & handwriting','03 / Apply  •  Подставьте изученное слово и тренируйте разборчивость.')
 y=sec('A. Слово в контексте',161);y=para('Используйте 10 слов урока, каждое один раз. Русская подсказка помогает выбрать изучаемое слово.',y,10)+8
 for i,w in enumerate(l['words'],1):y=para(f'{i:02}. {w["gap"].replace("___", "_______________")} ({w["ru"]})',y,10);y+=7
 for hand,ws in [('ПРАВАЯ РУКА',l['words'][:5]),('ЛЕВАЯ РУКА',l['words'][5:])]:
  y=sec(hand,y+7);y=para('   '.join(w['en'] for w in ws),y,17,'r','#81938e');y=lines(y+11,2,25)+3
 y=para('Повторите оставшиеся слова другой рукой на отдельном листе. Не ускоряйте письмо при напряжении.',y,9,color=gray);end(y)
 head(l,4,'Active writing','04 / Transfer  •  Используйте слова в новой ситуации, а не копируйте модель.')
 y=sec('Ваша задача',161);y=para(l['task'],y,12,'b')+13
 y=sec('План: цель → детали → вывод',y);y=lines(y+10,3,24)+8
 y=sec('Draft / Первый вариант',y);y=lines(y+10,6,25)+10
 y=sec('Revision / Улучшенный вариант',y);y=para('Проверьте смысл, грамматику и написание. Исправьте предложение либо объясните, почему правки не нужны. Для длинного текста используйте дополнительный лист.',y,10)+7
 y=lines(y+10,5,24);end(y)
 head(l,5,'Review & Feynman','05 / Reflect  •  Ключи и отложенная проверка; открывайте после попытки.')
 y=sec('Answer key / Ключи к страницам 2–3',161)
 for i in range(0,10,2):
  for j,x in enumerate([44,305]):
   w=l['words'][i+j];text(x,y,f'{i+j+1:02}. {w["en"]}',12,'b')
  y+=25
 y=sec('Модель для сравнения (не единственный ответ)',y+9);y=para(l['model'],y,11)+10
 y=sec('Feynman / Объясните своими словами',y);y=para(l['feynman'],y,11)+7;y=lines(y+10,3,24)+5
 y=sec('Мой журнал ошибок',y);y=para('Ошибка → правильное написание → причина / новый пример',y,10)+5;y=lines(y+10,3,24)+8
 y=sec('Отложенная проверка без образца',y)
 for d in [1,3,7,14,30]:
  text(44,y,f'День {d:02}    Дата __________    Вспомнил(а) _____ / 10',10);y+=22
 end(y)
assert page==100;c.save()
