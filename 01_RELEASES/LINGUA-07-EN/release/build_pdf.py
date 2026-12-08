from pathlib import Path
import json
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
from reportlab.lib.units import mm
P=Path(__file__).parent; data=json.loads((P/'content.json').read_text()); W,H=A4
for n,f in [('regular','DejaVuSans.ttf'),('bold','DejaVuSans-Bold.ttf')]: pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
c=canvas.Canvas(str(P/'English-Level-01-100p.pdf'),pagesize=A4); c.setTitle('LINGUA STUDIO | English Academy | Level 01'); navy='#193849'; gray='#546773'; teal='#176653'; line='#c2cbd0'
def text(x,y,t,size=11,font='regular',color=navy):
 c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,t)
def paragraph(t,y,size=11,width=W-88,x=44,font='regular',color=navy,leading=None):
 leading=leading or size*1.5
 for s in simpleSplit(t,font,size,width): text(x,y,s,size,font,color); y+=leading
 return y

def ruler(y,n=3,gap=27):
 for j in range(n):
  yy=y+j*gap;c.setStrokeColor(HexColor(line));c.setLineWidth(.65);c.line(44,H-yy,W-44,H-yy);c.setDash(2,3);c.setStrokeColor(HexColor('#dce1e4'));c.line(44,H-yy+10,W-44,H-yy+10);c.setDash()
 return y+n*gap

def page(l,part,title,subtitle):
 num=l['pages'][part-1];text(44,35,'LINGUA STUDIO   /   ENGLISH ACADEMY',10,'bold',teal);text(44,58,f"LEVEL 01   •   {l['id']}   •   {part}/5",9,'regular',gray);text(44,91,title,23,'bold');paragraph(subtitle,115,10,color=gray);c.setStrokeColor(HexColor(teal));c.line(44,H-135,W-44,H-135);c.setStrokeColor(HexColor(line));c.line(44,40,W-44,40);text(44,H-25,'Date: __________________     |     Personal practice',9,color=gray);text(W-85,H-25,f'{num:03}/100',9,'bold',gray)

def section(t,y): text(44,y,t,12,'bold',teal); return y+21
for l in data['lessons']:
 page(l,1,l['title'],'01 / Understand • Поймите правило и произнесите образец вслух.');y=section('Правило простыми словами',162);y=paragraph(l['rule'],y,12);y+=15;y=section('Vocabulary / Словарь',y)
 for w in l['words']:
  text(44,y,w['en'],16,'bold');text(265,y,w['ru'],11);y+=31
 y+=6;y=section('Worked example / Разобранный пример',y);y=paragraph(l['model'],y,16,font='bold');y+=12; y=paragraph('Прочитайте образец. Найдите знакомые слова. Объясните, что означает предложение, своими словами.',y);y+=16; ruler(y+20,3);c.showPage()
 page(l,2,'Handwriting lab','02 / Copy • Сначала разборчивость, затем скорость. Печатные образцы, не курсив.');y=162
 if l['id'] in ['EN01-01','EN01-02']:
  letters='Aa Bb Cc Dd Ee Ff Gg Hh Ii Jj Kk Ll Mm' if l['id'].endswith('01') else 'Nn Oo Pp Qq Rr Ss Tt Uu Vv Ww Xx Yy Zz'
  y=paragraph(letters,y,18,font='bold');y+=8; y=ruler(y+18,2,25)+5
 for hand in ['ПРАВАЯ РУКА','ЛЕВАЯ РУКА']:
  y=section(hand,y);y=paragraph('   '.join(w['en'] for w in l['words'][:3]),y,19,font='regular',color='#87969d');y=ruler(y+19,2,24)+7
  y=paragraph('   '.join(w['en'] for w in l['words'][3:]),y,18,color='#87969d');y=ruler(y+19,2,24)+12
 y=paragraph('Оцените отдельно каждую руку: форма букв, интервалы, ровность строки и комфорт. Не продолжайте при боли.',y,10,color=gray);c.showPage()
 page(l,3,'Spelling & grammar','03 / Practise • Закройте первую страницу. Впишите ответы самостоятельно.');y=162
 for i,item in enumerate(l['items'],1):
  y=paragraph(f'{i}. {item["q"]}',y,14,font='bold');y=ruler(y+25,2,27)+25
 y=section('Recall / Воспроизведение по памяти',y);y=paragraph('Закройте словарь. Вспомните английские слова по русским подсказкам.',y);y+=10
 for i,w in enumerate(l['words'],1):
  text(44,y,f'{i}. {w["ru"]}',11); c.setStrokeColor(HexColor(line));c.line(260,H-y+2,W-44,H-y+2);y+=24
 c.showPage()
 page(l,4,'Reading & writing','04 / Transfer • Примените правило в своей ситуации.');y=section('Read the model',162);y=paragraph(l['model'],y,17,font='bold');y+=18;y=paragraph(l['reading']['q'],y,13,font='bold');y=ruler(y+24,2,28)+22;y=section('Your own text / Самостоятельная работа',y);y=paragraph(l['transfer'],y,12);y=ruler(y+28,7,29)+12;y=paragraph('Проверьте: смысл понятен? Есть заглавная буква и точка там, где нужны? Слова написаны верно? Правило применено?',y,10,color=gray);c.showPage()
 page(l,5,'Review & correction','05 / Reflect • Откройте ключи только после самостоятельной попытки.');y=section('Answer key / Ключи к странице 3',162)
 for i,item in enumerate(l['items'],1): y=paragraph(f'{i}. {item["a"]}',y,13,font='bold')
 y+=10;y=paragraph('Словарь: '+ ' • '.join(w['en'] for w in l['words']),y,11);y+=12;y=paragraph('Ответ на вопрос по тексту: '+l['reading']['a'],y,12);y+=20;y=section('Feynman / Объясните правило',y);y=paragraph('Объясните тему простыми словами, как для начинающего. Придумайте свой пример, отметьте непонятное и исправьте объяснение.',y,11);y=ruler(y+24,3,25)+13;y=section('My mistakes / Мои ошибки',y);y=ruler(y+8,3,24)+12;y=paragraph('Отложенная проверка без образца: 1 день ______   3 дня ______   7 дней ______',y,10);y=paragraph('Отметка: выполнено / требуется повтор. Свободный текст проверяется по рубрике, не по единственному ключу.',y+12,10,color=gray);c.showPage()
c.save()
