from pathlib import Path
import json,sys,html,random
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
exceptions.update({'feynman':'фейнман','foiz':'фоиз','foizga':'фоизга','foizi':'фоизи','printer':'принтер','printerning':'принтернинг','skaner':'сканер','filtrlash':'фильтрлаш','funksiya':'функция','funksiyasini':'функциясини','funksiyasi':'функцияси','reyestr':'реестр','reyestrini':'реестрини','maqsad':'мақсад','dekabrga':'декабрга','metodologiya':'методология','pilot':'пилот','variant':'вариант','oʻquv':'ўқув','taalluqli':'тааллуқли','abzas':'абзац','biriktirishi':'бириктириши'})
keys='title ru rule facts good excellent pro task correct wrong'.split()
D=[]
for i,line in enumerate((P/'lessons.txt').read_text().splitlines(),1):
 vals=line.split('|');assert len(vals)==len(keys),(i,vals)
 lot=dict(zip(keys,vals)); cy={k:(v if k=='ru' else cyr(v)) for k,v in lot.items()};D.append(dict(id=i,lot=lot,cyr=cy))
(P/'levels.json').write_text(json.dumps(D,ensure_ascii=False,indent=2))
for n,f in [('N','DejaVuSans.ttf'),('B','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
W,H=A4
ink='#192C2B'; green='#235B49'; muted='#5C6C69'
for script,tag in [('cyr','CYR'),('lot','LOT')]:
 c=canvas.Canvas(str(P/f'Davlat-PRO-3-{tag}-160p.pdf'),pagesize=A4);c.setTitle(f'DAVLAT XIZMATI PRO 3.0 — {tag}')
 def p(text,y,size=12,bold=False,color=ink):
  st=ParagraphStyle('p',fontName='B' if bold else 'N',fontSize=size,leading=size*1.45,textColor=HexColor(color),spaceAfter=0)
  a=Paragraph(html.escape(text).replace('\n','<br/>'),st);_,h=a.wrap(W-88,1000);assert y-h>42,(i,pg,text,y,h);a.drawOn(c,44,y-h);return y-h-10
 def lines(y,n):
  c.setStrokeColor(HexColor('#CBD6D1'));c.setLineWidth(.5)
  for j in range(n):
   if y-j*21<48:break
   c.line(44,y-j*21,W-44,y-j*21)
 def start(i,pg,title):
  c.setFillColor(HexColor(green));c.rect(0,H-11,W,11,fill=1,stroke=0);c.setFont('B',10);c.drawString(44,H-38,'DAVLAT XIZMATI PRO / 03');c.setFont('N',9);c.drawRightString(W-44,H-38,f'{tag}  |  LEVEL {i:02d} / 40');c.setStrokeColor(HexColor('#CBD6D1'));c.line(44,H-48,W-44,H-48)
  c.setFont('N',9);c.setFillColor(HexColor(muted));c.drawString(44,28,'Учебная тетрадь • условные ситуации • не ведомственный шаблон');c.drawRightString(W-44,28,f'{(i-1)*4+pg:03d} / 160')
  return p(title,H-69,22,True,green)
 for item in D:
  i=item['id'];d=item[script]
  for pg in range(1,5):
   y=start(i,pg,d['title'])
   y=p(d['ru']+' / '+['','01 Теория и образец','02 Практика без подсказок','03 Сравнение и редактура','04 Фейнман и контроль'][pg],y,11,True,muted)
   if pg==1:
    y=p('Простое объяснение',y,12,True,green);y=p(d['rule'],y,15);y=p('Исходная ситуация (учебная)',y,12,True,green);y=p(d['facts'],y,13);y=p('Базовый образец',y,12,True,green);y=p(d['good'],y,16);y=p('Перепишите образец правой рукой. Затем левой, если комфортно. Скажите, что означает текст.',y,10);y=p('Правая рука',y,10,True);lines(y-6,3);y-=76;y=p('Левая рука',y,10,True);lines(y-6,4)
   elif pg==2:
    y=p('Закройте предыдущую страницу. Выполните самостоятельно.',y,11,True,green);y=p(d['task'],y,14);y=p('План: что известно? Что нужно написать? Что неизвестно?',y,11);lines(y-4,4);y-=100;y=p('Первый вариант',y,11,True,green);lines(y-6,16)
   elif pg==3:
    for label,key in [('Хороший / базовый','good'),('Отличный / точный','excellent'),('Профессиональный / полный','pro')]:
     y=p(label,y,12,True,green);y=p(d[key],y,12)
    y=p('Образцы относятся к исходной ситуации, а не к новому заданию. Сравните: точность, ясность, полнота. Не переносите чужие факты.',y,10);y=p('Улучшенный вариант вашего текста',y,11,True,green);lines(y-6,15)
   else:
    y=p('Объясните своими словами так, чтобы понял начинающий. Приведите новый пример.',y,12,True,green);lines(y-5,5);y-=120;y=p('Где вы запутались? Как исправите объяснение?',y,11,True);lines(y-5,4);y-=99;y=p('Контроль: выберите верное утверждение',y,12,True,green)
    opts=[d['correct'],d['wrong']] if i%2 else [d['wrong'],d['correct']];y=p('A. '+opts[0],y,11);y=p('B. '+opts[1],y,11);y=p('Ответ: ______   Почему? _______________________________',y,11);y=p('Самопроверка: ответ '+('A' if i%2 else 'B')+' (закройте эту строку до ответа).',y,9,False,muted);y=p('Повторить без подсказки: 1 день ____  3 дня ____  7 дней ____',y,10);lines(y-5,4)
   c.showPage()
 c.save()
