from pathlib import Path
import json, subprocess, base64, tempfile
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent; C=json.loads((P/'level2.json').read_text()); W,H=A4
for n,f in [('regular','DejaVuSans.ttf'),('bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
navy='#193849';teal='#176653';gray='#546773';line='#bac8cd'
c=canvas.Canvas(str(P/'English-Level-02-100p.pdf'),pagesize=A4);c.setTitle('LINGUA STUDIO / Level 02 / Sounds and spelling')
def text(x,y,t,size=11,font='regular',color=navy):
 c.setFont(font,size);c.setFillColor(HexColor(color));c.drawString(x,H-y,t)
def para(t,y,size=11,font='regular',color=navy,x=44,w=W-88):
 for s in simpleSplit(t,font,size,w):text(x,y,s,size,font,color);y+=size*1.5
 return y
def head(l,k,title,sub):
 num=(int(l['id'][-2:])-1)*5+k;text(44,34,'LINGUA STUDIO   /   ENGLISH ACADEMY',10,'bold',teal);text(44,56,f"LEVEL 02  •  {l['id']}  •  {k}/5",9,color=gray);para(title,91,23,'bold');para(sub,117,10,color=gray);c.setStrokeColor(HexColor(teal));c.line(44,H-138,W-44,H-138);c.setStrokeColor(HexColor(line));c.line(44,40,W-44,40);text(44,H-25,'Date: __________________   |   Personal practice',9,color=gray);text(W-87,H-25,f'{num:03}/100',9,'bold',gray)
def sec(t,y):text(44,y,t,12,'bold',teal);return y+22
def rules(y,n=3,gap=26):
 for i in range(n):
  z=y+i*gap;c.setStrokeColor(HexColor(line));c.setLineWidth(.6);c.line(44,H-z,W-44,H-z);c.setDash(2,3);c.setStrokeColor(HexColor('#dce3e5'));c.line(44,H-z+10,W-44,H-z+10);c.setDash()
 return y+n*gap
for l in C['lessons']:
 head(l,1,l['title'],'01 / Understand • Прочитайте объяснение, затем прослушайте слова в приложении.');y=sec('Правило простыми словами',162);y=para(l['rule'],y,12)+12;y=sec('Sound bank / Словарь звуков',y)
 for w in l['words']:
  text(44,y,w['en'],16,'bold');text(220,y,'/'+w['ipa']+'/',13);text(365,y,w['ru'],10);y+=32
 y+=8;y=sec('Read aloud / Чтение вслух',y);y=para(l['model'],y,16,'bold')+10;y=para('Прослушайте модель, повторите медленно три раза. Затем произнесите фразу без подсказки. Сосредоточьтесь на разборчивости.',y,11);y=sec('Моё объяснение правила',y+16);rules(y+20,3);c.showPage()
 head(l,2,'Handwriting & sound map','02 / Copy • Печатный образец. Пишите разборчиво, без напряжения.');y=162
 for hand in ['ПРАВАЯ РУКА','ЛЕВАЯ РУКА']:
  y=sec(hand,y)
  for ws in [l['words'][:3],l['words'][3:]]:
   y=para('     '.join(w['en'] for w in ws),y,21,'regular','#83969c');y=rules(y+15,2,27)+8
  y+=8
 y=sec('Sound map / Связь звука и букв',y);y=para('Выберите два слова. Перепишите их, выделите буквы, передающие изучаемый звук, и запишите транскрипцию.',y,11);rules(y+20,3);c.showPage()
 head(l,3,'Listening & spelling','03 / Practise • Закройте словарь. Ответы на пятой странице.');y=sec('Knowledge check / Выберите один ответ',162)
 for i,q in enumerate(l['quiz'],1):
  y=para(f'{i}. {q["q"]}',y,13,'bold');y=para('     '.join(f'{chr(65+j)}. {o}' for j,o in enumerate(q['options'])),y,11);y+=23
 y=sec('Audio dictation / Диктант',y);y=para(f'В приложении откройте {l["id"]}, режим «Диктант». Прослушайте шесть слов, не открывая написание. Впишите их.',y,11)+10
 for i in range(6):
  text(44,y,f'{i+1}.',11);c.setStrokeColor(HexColor(line));c.line(69,H-y+2,W-44,H-y+2);y+=29
 y=para('Без аудио: попросите другого человека прочитать слова в порядке словаря. Не засчитывайте чтение как аудирование.',y+8,10,color=gray);c.showPage()
 head(l,4,'Speaking & writing','04 / Transfer • Самостоятельное применение в новой ситуации.');y=sec('Shadowing / Повторение за образцом',162);y=para(l['model'],y,17,'bold')+10;y=para('1. Прослушайте фразу. 2. Повторите по частям. 3. Произнесите целиком. 4. Запишите себя на телефон или в цифровой лаборатории и сравните с образцом.',y,11)+20;y=sec('Your own text / Ваш текст',y);y=para(l['transfer'],y,12)+8;y=rules(y+18,6,27)+12;y=sec('Самопроверка произношения',y);y=para('Понятны ли слова? Различаются ли целевые звуки? Сохраняется ли ударение? Запишите один трудный фрагмент и повторите.',y,11);rules(y+20,3);c.showPage()
 head(l,5,'Review & correction','05 / Reflect • Ключи, метод Фейнмана, отложенная проверка.');y=sec('Answer key / Ключи',162)
 for i,q in enumerate(l['quiz'],1):y=para(f'{i}. {q["a"]}',y,13,'bold')
 y+=12;y=para('Диктант (порядок словаря): '+', '.join(w['en'] for w in l['words']),y,11)+14;y=sec('Feynman / Объясните своими словами',y);y=para('Представьте, что объясняете тему начинающему. Чем отличаются звуки или окончания? Приведите свой пример. Что осталось непонятным?',y,11);y=rules(y+20,3,26)+10;y=sec('My mistakes / Работа над ошибками',y);y=rules(y+10,4,26)+12;y=para('Контроль без образца: 1 день ______   3 дня ______   7 дней ______',y,10);para('Оценка произношения — самостоятельная или преподавателем. Автоматическая проверка ответов не заменяет устную оценку.',y+13,10,color=gray);c.showPage()
c.save()
# offline audio: espeak British English synthetic, clearly labelled; separate sample for each word and model sentence
samples=sorted({w['en'] for l in C['lessons'] for w in l['words']}|{l['model'] for l in C['lessons']}|{q['audio'] for q in C['diagnostic'] if 'audio' in q})
audio={}
with tempfile.TemporaryDirectory() as t:
 for i,s in enumerate(samples):
  wav=Path(t)/'a.wav';mp3=Path(t)/'a.mp3';subprocess.run(['espeak','-v','en-gb','-s','145','-w',str(wav),'[[lIv]]' if s=='live' else s],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(wav),'-ac','1','-b:a','32k',str(mp3)],check=True);audio[s]=base64.b64encode(mp3.read_bytes()).decode()
(P/'audio.json').write_text(json.dumps(audio));print('audio clips',len(audio))
