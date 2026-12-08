from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import json, re
root=Path('/mnt/data'); work=root/'lingua4'
langs=['ru','uzc','uz']; names=['Русский язык','Ўзбек тили · кирилл','O‘zbek tili · lotin']
levels=['Базовое письмо','Грамотное письмо','Длинные слова','Деловая лексика','Связные предложения']
notes=['Сохраняйте высоту строчных букв. Пишите без нажима, медленно.','Сначала прочитайте слово по буквам. Проверьте каждую букву и знак.','Разделите длинное слово на удобные части, затем запишите целиком.','Сохраняйте пробел между словами. Проверяйте написание каждого слова.','Начните с прописной буквы, сохраните пробелы и конечный знак.']
rules=json.loads((work/'rules.json').read_text())
focus=['Ровная строка','Точное написание','Одинаковая высота','Интервалы между словами','Связность и разборчивость','Проверка без образца']
data={k:[] for k in langs}
for i,line in enumerate((work/'content.txt').read_text().splitlines()):
 for k,col in zip(langs,line.split('|')):
  words=col.split(';'); data[k].append([w.lower() if i<24 else w for w in words])
assert all(len(v)==30 and all(len(x)==3 for x in v) for v in data.values())
(work/'courses.json').write_text(json.dumps(data,ensure_ascii=False,indent=2))
for name,path in [('Body','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),('Bold','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),('Model','/usr/share/fonts/truetype/dejavu/DejaVuSerif-Italic.ttf')]: pdfmetrics.registerFont(TTFont(name,path))
W,H=A4; ink='#183047'; soft='#566779'; light='#c6cdd4'; faint='#d4d9df'; margin=42; right=W-margin

def text(c,x,y,s,size=10,font='Body',color=ink):
 c.setFillColor(HexColor(color)); c.setFont(font,size); c.drawString(x,y,s)
def rule(c,y,x=margin,x2=right,color=light,dash=False):
 c.setStrokeColor(HexColor(color)); c.setLineWidth(.45); c.setDash(2,3) if dash else c.setDash(); c.line(x,y,x2,y); c.setDash()
def fit(s,maxw,size,font='Model'):
 return min(size, size*maxw/max(1,pdfmetrics.stringWidth(s,font,size)))
def header(c,name,level,page,subtitle):
 text(c,margin,H-38,'LINGUA STUDIO  /  WRITING LAB',9,'Bold',soft)
 c.setFont('Body',9);c.setFillColor(HexColor(soft));c.drawRightString(right,H-38,page)
 rule(c,H-49,color=ink)
 text(c,margin,H-80,name,23,'Bold');text(c,margin,H-105,level,14,'Bold');text(c,margin,H-125,subtitle,9,'Body',soft)
def guides(c,base,x=margin,x2=right):
 rule(c,base,x,x2);rule(c,base+15,x,x2,'#d5dbe0',True);rule(c,base-7,x,x2,'#e0e4e8',True)
def footer(c,n):
 rule(c,56,color=ink);text(c,margin,42,'Дата: __________   Правая: ___/5   Левая: ___/5   Ошибки: ___',9,'Body',soft)
 text(c,margin,28,'Качество: 1–5 по разборчивости. При боли или напряжении сделайте перерыв.',8,'Body',soft)
for k,name in zip(langs,names):
 p=root/f'Lingua-4-{k}-30p.pdf';c=canvas.Canvas(str(p),pagesize=A4);c.setTitle(f'LINGUA STUDIO 4.0 — {name}')
 for i,words in enumerate(data[k]):
  lv=i//6; header(c,name,f'Уровень {lv+1} · {levels[lv]}',f'{i+1:02d} / 30',f'Урок {i%6+1}/6  •  {focus[i%6]}')
  text(c,margin,H-144,rules[k][i] if i<24 else notes[lv],8.5,'Body',soft)
  text(c,margin,H-160,'Обведите светлый образец, затем напишите без подсказки. Повторите другой рукой.',8.5,'Body',soft)
  for j,w in enumerate(words):
   y=H-194-j*198; text(c,margin,y,w,fit(w,right-margin,33),'Model');
   for hand,base in [('ПРАВАЯ',y-38),('ЛЕВАЯ',y-116)]:
    text(c,margin,base+20,hand,7,'Bold',soft);guides(c,base);guides(c,base-22);guides(c,base-44)
    text(c,margin+4,base+1,w,fit(w,right-margin-8,20),'Model','#bec6ce')
  footer(c,i+1);c.showPage()
 c.save()
# Two printable supplementary formats, per language.
for typ in ['Guidelines','Error-Log']:
 c=canvas.Canvas(str(root/f'Lingua-4-{typ}.pdf'),pagesize=A4)
 for k,name in zip(langs,names):
  header(c,name,'Чистые прописи' if typ=='Guidelines' else 'Личный словарь ошибок','ДОП. ЛИСТ','Распечатывайте столько раз, сколько нужно. Уровень: ____  Дата: __________')
  if typ=='Guidelines':
   for j,hand in enumerate(['Правая рука','Левая рука']):
    y=H-165-j*300;text(c,margin,y,hand,13,'Bold')
    for n in range(8):guides(c,y-38-n*31)
  else:
   for j in range(5):
    y=H-160-j*118;text(c,margin,y,f'{j+1}. Ошибка: ________________________  Верно: ________________________',10)
    text(c,margin,y-20,'Правило / причина: __________________________________________________',9,'Body',soft)
    text(c,margin,y-37,'Правая рука',8,'Bold',soft);guides(c,y-58)
    text(c,margin,y-77,'Левая рука',8,'Bold',soft);guides(c,y-98)
  footer(c,0);c.showPage()
 c.save()
