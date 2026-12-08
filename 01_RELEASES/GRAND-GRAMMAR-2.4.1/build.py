from pathlib import Path
import json, random, subprocess, base64, re, html
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph
from reportlab.lib.styles import ParagraphStyle
P=Path(__file__).resolve().parent
units=[]
for line in (P/'units.txt').read_text().splitlines():
 if not line.strip():continue
 if line.startswith('# '):
  en,ru=map(str.strip,line[2:].split('|'));u={'en':en,'ru':ru,'n':len(units)+1,'questions':[],'visual':[],'contrast':[]};units.append(u);continue
 typ,*v=map(str.strip,line.split('|'))
 if typ=='R':u['rule']=v[0]
 elif typ=='V':u['visual'].append(v)
 elif typ=='C':u['contrast'].append(v)
 elif typ=='READ':u['reading']=v
 elif typ=='L':u['listening']=v[0]
 elif typ in ('S','W'):u[typ]=v
 else:
  if typ=='B':
   a,q=v; w=a.split();random.Random(u['n']*100+len(u['questions'])).shuffle(w);q='Соберите нейтральное предложение: '+q; why='Сравните с целевой моделью урока. Другие естественные порядки слов могут быть допустимы.';opts=w
  else:
   q,a,why=v;opts=[]
  if typ=='RQ':q=q.replace(' (him)','')
  if typ=='E' and q.startswith('Lives near'):q+=' (подлежащее he)'
  if typ=='E' and q.startswith('The room is ready,'):q+=' (разделите точкой)'
  if typ=='E' and q.startswith('Because I am late'):q+=' (сохраните because)'
  if typ=='E' and q.startswith('She don\'t'):q+=' (используйте сокращение)'
  if typ=='X' and q.startswith('Build:'):
   q='Соберите: '+q[6:].strip()
  u['questions'].append(dict(id=f"u{u['n']:02}-{len(u['questions'])+1:02}",typ=typ,q=q,a=a,why=why,words=opts))
assert len(units)==10 and all(len(u['questions'])==25 for u in units),[(u['n'],len(u['questions'])) for u in units]
for u in units:
 first=re.split(r'(?<=[.!?])\s+',u['listening'])[0]
 u['questions'].append(dict(id=f"u{u['n']:02}-26",typ='D',q='Запишите первое предложение или первый вопрос из аудио. Сохраните знак в конце.',a=first,why='Сверьте написание, порядок слов и пунктуацию с расшифровкой.',words=[]))
(P/'curriculum.json').write_text(json.dumps(units,ensure_ascii=False,indent=2))
# Audio files, embedded separately into the app.
(P/'audio').mkdir(exist_ok=True)
for u in units:
 f=P/'audio'/f"u{u['n']:02}.mp3"
 if not f.exists():
  wav=P/'audio'/'temp.wav';subprocess.run(['espeak','-v','en-gb','-s','145','-w',str(wav),u['listening']],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
  subprocess.run(['ffmpeg','-y','-loglevel','error','-i',str(wav),'-af','loudnorm=I=-19:TP=-1.5:LRA=7','-codec:a','libmp3lame','-b:a','64k',str(f)],check=True);wav.unlink()
# print engine
for name,file in [('Reg','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
W,H=A4; M=43; width=W-2*M
ink=HexColor('#203833');green=HexColor('#285d4c');muted=HexColor('#536d63');pale=HexColor('#eaf1eb');line=HexColor('#c4d2ca');gold=HexColor('#a37d42')
class Book:
 def __init__(self,name,kind):self.c=canvas.Canvas(str(P/name),pagesize=A4);self.c.setTitle(kind+' | GRAND GRAMMAR ACADEMY');self.kind=kind;self.page=0
 def start(self,u,section,title,desc=''):
  self.page+=1;c=self.c;c.setFillColor(green);c.rect(0,H-12,W,12,fill=1,stroke=0);c.setFont('Bold',9);c.drawString(M,H-35,'LINGUA STUDIO  /  GRAND GRAMMAR ACADEMY');c.setFont('Reg',9);c.drawRightString(W-M,H-35,f'PART 01  /  UNIT {u["n"]:02}');self.y=H-58
  self.p(section,9,True,green,after=7);self.p(title,21,True,ink,after=6);self.p(u['en']+'  •  '+u['ru'],10,False,muted,after=10)
  if desc:self.p(desc,10,False,muted,after=14)
 def p(self,text,size=11,bold=False,color=ink,after=7):
  pp=Paragraph(html.escape(str(text)).replace('\n','<br/>'),ParagraphStyle('p',fontName='Bold' if bold else 'Reg',fontSize=size,leading=size*1.42,textColor=color,spaceAfter=0));_,h=pp.wrap(width,1000);self.y-=h;pp.drawOn(self.c,M,self.y);self.y-=after
 def rule(self,n=1,step=22):
  self.c.setStrokeColor(line);self.c.setLineWidth(.6)
  for _ in range(n):self.y-=step;self.c.line(M,self.y,W-M,self.y)
  self.y-=9
 def section(self,t):self.p(t,11,True,green,after=7)
 def examples(self,u):
  for a,b,why in u['visual']:
   self.c.setFillColor(pale);self.c.roundRect(M,self.y-31,width,31,5,fill=1,stroke=0);self.c.setFillColor(green);self.c.setFont('Bold',12);self.c.drawString(M+10,self.y-20,a);self.c.setFillColor(ink);self.c.setFont('Reg',12);self.c.drawString(M+15+pdfmetrics.stringWidth(a,'Bold',12),self.y-20,b);self.y-=39;self.p(why,10,False,muted,after=10)
 def question(self,q,n=1):
  self.p(q['id']+'  '+q['q'],11,True,after=3)
  if q['words']:self.p('  /  '.join(q['words']),11,False,green,after=3)
  self.rule(n,20)
 def end(self):
  if self.y<57:raise RuntimeError(f'Overflow {self.kind} page {self.page} y={self.y}')
  c=self.c;c.setStrokeColor(line);c.line(M,46,W-M,46);c.setFillColor(muted);c.setFont('Reg',8);c.drawString(M,31,self.kind+'  •  Авторский учебный материал');c.drawRightString(W-M,31,f'{self.page:03}');c.showPage()
 def close(self):self.c.save()
b=Book('Grammar-01-Sentence-Foundation-100p.pdf','SENTENCE FOUNDATION')
k=Book('Grammar-01-Answer-Key-20p.pdf','ANSWER KEY')
for u in units:
 Q=lambda t:[q for q in u['questions'] if q['typ']==t]
 b.start(u,'01 / UNDERSTAND','Понять правило','Цель: уверенно распознавать и строить целевую конструкцию в обычном английском предложении.')
 b.p(u['rule'],12,after=17);b.section('Три опорные модели');b.examples(u);b.section('Своими словами');b.p('Сформулируйте правило так, чтобы его понял начинающий. Назовите одно ограничение правила.');b.rule(3);b.end()
 b.start(u,'02 / CONTRAST','Сравнить конструкции','Прочитайте пары вслух. Сравните не только форму, но и смысл. Вторая форма не всегда неверна во всех контекстах.')
 for a,z,why in u['contrast']:
  b.p('Целевой вариант: '+a,12,True,green);b.p('Сравните: '+z,11,False,muted);b.p(why,11,after=13)
 b.section('Наблюдение');b.p('Выберите одну пару. Объясните разницу и придумайте ещё два примера.');b.rule(5);b.end()
 b.start(u,'03 / FORM','Выбор и воспроизведение','Закройте теорию. Впишите форму, затем объясните выбор.');[b.question(q,2) for q in Q('F')];b.section('Самопроверка');b.p('Отметьте уверенность:  низкая  /  средняя  /  высокая');b.end()
 b.start(u,'04 / CONSTRUCT','Конструктор предложений','Соберите все слова в нейтральном порядке. Затем напишите свой вариант с другой лексикой.');[b.question(q,3) for q in Q('B')];b.end()
 b.start(u,'05 / TRANSFORM','Преобразование','Сохраните исходный смысл настолько, насколько допускает заданное изменение.');[b.question(q,3) for q in Q('T')];b.section('Объясните одно изменение');b.rule(2);b.end()
 b.start(u,'06 / READ','Грамматика в тексте','Оригинальный учебный текст. Сначала прочитайте целиком, затем выполните задания.')
 b.p(u['reading'][0],15,True,green);b.p(u['reading'][1],13,after=14);[b.question(q,1) for q in Q('RQ')];b.section('Анализ языка');b.p('Выпишите два предложения с изучаемой конструкцией. Подчеркните ключевые элементы и поясните их роль.');b.rule(5);b.end()
 b.start(u,'07 / LISTEN','Аудирование и диктант',f'В приложении откройте Unit {u["n"]:02} → Listening. Файл: audio/u{u["n"]:02}.mp3. Не смотрите расшифровку до ответа.')
 b.p('1. Прослушайте запись целиком.  2. Прослушайте ещё раз и ответьте.  3. Запишите одно услышанное предложение.  4. Сверьте с расшифровкой в книге ответов.',11,after=16);[b.question(q,2) for q in Q('LQ')];b.section('Диктант: первое предложение или вопрос');b.question(Q('D')[0],3);b.end()
 b.start(u,'08 / SPEAK','Самостоятельная речь','Сначала подготовьте ключевые слова, затем ответьте вслух без чтения. Запишите голос в приложении, если доступен микрофон.')
 b.p(u['S'][0],13,True,after=16);b.section('План речи: ключевые слова');b.rule(4);b.section('Первая попытка: 30–60 секунд');b.p('Отметьте: понятность смысла, наличие целевой конструкции, порядок слов, согласование.');b.rule(3);b.section('Вторая попытка');b.p('Исправьте одну ошибку. Повторите ответ без подсказки.');b.rule(4);b.end()
 b.start(u,'09 / WRITE & EDIT','Письмо и редактура','Сначала исправьте три примера, затем перенесите правило в собственную работу.')
 [b.question(q,1) for q in Q('E')];b.section('Самостоятельное письмо');b.p(u['W'][0],11,True);b.rule(5);b.section('Редактура');b.p('Перечитайте работу. Исправьте одну конструкцию, уточните смысл, запишите улучшенный вариант.');b.rule(3);b.end()
 b.start(u,'10 / MASTERY','Контроль без подсказок','Три новых контрольных задания. Проверьте только после завершения.');[b.question(q,2) for q in Q('X')];b.section('Фейнман');b.p('Объясните правило без терминов. Создайте свой пример и контрпример, объясните разницу.');b.rule(4);b.section('План повторения');b.p('Дата: _________   Повторение: +1 день / +3 дня / +7 дней / +14 дней / +30 дней');b.rule(1);b.end()
 k.start(u,'KEY A / PRACTICE','Ответы и пояснения','Допустимы другие грамматически правильные формулировки, если сохраняют условие задания.')
 for q in [x for x in u['questions'] if x['typ'] in ('F','B','T','E')]:k.p(q['id']+'  '+q['a']+' — '+q['why'],9.4,after=6)
 k.end();k.start(u,'KEY B / TRANSFER','Чтение, аудио и контроль');k.section('Расшифровка');k.p(u['listening'],10,after=8)
 for q in [x for x in u['questions'] if x['typ'] in ('RQ','LQ','D','X')]:k.p(q['id']+'  '+q['a']+' — '+q['why'],9.6,after=5)
 k.section('Образец устного ответа');k.p(u['S'][1],10);k.section('Образец письменной работы');k.p(u['W'][1],10);k.end()
b.close();k.close();print('PDF created',b.page,k.page)
# App data includes original audio, not externally downloaded material.
audio={str(u['n']):'data:audio/mpeg;base64,'+base64.b64encode((P/'audio'/f"u{u['n']:02}.mp3").read_bytes()).decode() for u in units}
if (P/'app-template.html').exists():
 (P/'Grand-Grammar-Academy-2.4.1.html').write_text((P/'app-template.html').read_text().replace('__DATA__',json.dumps(units,ensure_ascii=False).replace('</','<\\/')).replace('__AUDIO__',json.dumps(audio)))
