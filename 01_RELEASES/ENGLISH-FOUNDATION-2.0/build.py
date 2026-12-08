from pathlib import Path
import json,csv,subprocess,base64,io,re
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
from reportlab.lib.utils import simpleSplit
P=Path(__file__).parent; R=P.parent
W,H=A4
for n,f in [('Regular','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Italic','DejaVuSans-Oblique.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
groups=[g.strip().splitlines() for g in (P/'words.txt').read_text().split('---')]; units=[]
for i,(g,l) in enumerate(zip(groups,(P/'units.txt').read_text().splitlines()),1):
 t,ru,goal,gram,rule,reading,rq1,ra1,rq2,ra2,listen,lq1,la1,lq2,la2,gq1,ga1,gq2,ga2,gq3,ga3,speak,write,model,feyn=l.split('|')
 words=[dict(id=f'u{i:02d}w{j:02d}',en=w.split('|')[0],ru=w.split('|')[1],example=w.split('|')[2]) for j,w in enumerate(g,1)]
 units.append(dict(id=i,title=t,ru=ru,goal=goal,grammar=gram,rule=rule,reading=reading,listen=listen,rq=[[rq1,ra1],[rq2,ra2]],lq=[[lq1,la1],[lq2,la2]],gq=[[gq1,ga1],[gq2,ga2],[gq3,ga3]],speak=speak,write=write,model=model,feyn=feyn,words=words))
assert len(units)==10 and len(set(w['en'].lower() for u in units for w in u['words']))==200
(P/'units.json').write_text(json.dumps(units,ensure_ascii=False,indent=2))
with (P/'Foundation-Vocabulary-200.csv').open('w',encoding='utf-8-sig',newline='') as f:
 cw=csv.writer(f);cw.writerow(['unit','id','word','meaning_ru','example']);cw.writerows([u['id'],w['id'],w['en'],w['ru'],w['example']] for u in units for w in u['words'])
# Audio from local synthesis, no external service
(P/'audio').mkdir(exist_ok=True); audio={}
for u in units:
 mp=P/'audio'/f"unit-{u['id']:02d}.mp3"; wav=subprocess.check_output(['espeak','-v','en-gb','-s','135','--stdout',u['listen']]);subprocess.run(['ffmpeg','-loglevel','error','-y','-i','pipe:0','-codec:a','libmp3lame','-b:a','48k',str(mp)],input=wav,check=True);audio[str(u['id'])]='data:audio/mpeg;base64,'+base64.b64encode(mp.read_bytes()).decode()
GREEN='#173D32'; INK='#253B34'; MUTED='#59736A'; LIGHT='#E7EFEA'; BORDER='#CDDAD2'
class Book:
 def __init__(self,path,sub):self.c=canvas.Canvas(str(path),pagesize=A4);self.c.setTitle(sub);self.sub=sub;self.page=0
 def start(self,u,title):
  self.page+=1;c=self.c;c.setFillColor(HexColor(GREEN));c.rect(0,H-83,W,83,fill=1,stroke=0);c.setFillColor(HexColor('#D3E6DB'));c.setFont('Bold',9);c.drawString(40,H-25,f'LINGUA STUDIO  /  ENGLISH 2.0  /  UNIT {u["id"]:02d}');c.setFillColor(HexColor('#FFFFFF'));c.setFont('Bold',19);c.drawString(40,H-51,title);c.setFont('Regular',10);c.drawString(40,H-68,u['title']+'  ·  '+u['ru']);self.y=H-110
 def text(self,t,size=11,bold=False,color=INK,space=8):
  font='Bold' if bold else 'Regular';self.c.setFillColor(HexColor(color));self.c.setFont(font,size)
  for ln in simpleSplit(t,font,size,W-80):self.c.drawString(40,self.y,ln);self.y-=size*1.38
  self.y-=space
 def label(self,t):self.text(t,10,True,GREEN,5)
 def lines(self,n=3,gap=23):
  self.c.setStrokeColor(HexColor(BORDER));self.c.setLineWidth(.6)
  for _ in range(n):self.y-=gap;self.c.line(40,self.y,W-40,self.y)
  self.y-=12
 def end(self):
  assert self.y>50,(self.page,self.y);c=self.c;c.setStrokeColor(HexColor(BORDER));c.line(40,42,W-40,42);c.setFont('Regular',8);c.setFillColor(HexColor(MUTED));c.drawString(40,27,self.sub);c.drawRightString(W-40,27,f'{self.page:03d}');c.showPage()
 def save(self):self.c.save()
b=Book(P/'English-International-Foundation-100p.pdf','FOUNDATION · A4 · Original learning materials')
for u in units:
 b.start(u,'01 / Understand');b.label('ЦЕЛЬ УРОКА');b.text(u['goal'],15,True);b.label('СНАЧАЛА ПОНЯТЬ');b.text(u['rule'],12);b.label('ПРИМЕРЫ');
 for w in u['words'][:4]:b.text(w['example'],12,True)
 b.label('ПЕРВАЯ ПОПЫТКА');b.text('Прочитайте примеры вслух. Затем закройте их и напишите два предложения по памяти.');b.lines(5);b.label('МЕТОД ФЕЙНМАНА');b.text(u['feyn']);b.lines(2);b.end()
 for half in range(2):
  b.start(u,f'0{half+2} / Vocabulary {"A" if half==0 else "B"}');b.text('Прочитайте слово и пример. Произнесите вслух. Закройте английское слово и вспомните его.',10)
  for w in u['words'][half*10:half*10+10]:
   b.text(w['en']+'  —  '+w['ru'],12,True,space=1);b.text(w['example'],10,space=3);b.lines(1,12)
  b.end()
 b.start(u,'04 / Reading');b.label('READ THE STORY');b.text(u['reading'],14);b.label('ANSWER IN ENGLISH');
 for q,a in u['rq']:b.text(q,12,True);b.lines(3)
 b.label('UNDERSTANDING');b.text('Подчеркните три изученных слова, найдите подлежащее и глагол в одном предложении. Перескажите текст двумя простыми предложениями.');b.lines(4);b.end()
 b.start(u,'05 / Listening');b.text(f'Откройте цифровой урок {u["id"]:02d} или файл audio/unit-{u["id"]:02d}.mp3. Не смотрите расшифровку до ответа. Аудио синтезировано.');b.label('FIRST LISTEN');b.text('Прослушайте запись полностью. Запишите, о чём она.');b.lines(3);b.label('SECOND LISTEN');
 for q,a in u['lq']:b.text(q,12,True);b.lines(2)
 b.label('DICTATION');b.text('Включите запись снова. Запишите услышанное, затем сравните с расшифровкой в ключах.');b.lines(5);b.end()
 b.start(u,'06 / Grammar & pronunciation');b.label(u['grammar']);b.text(u['rule'],12);b.label('CHOOSE THE CORRECT FORM');
 for q,a in u['gq']:b.text(q,13,True);b.lines(2)
 b.label('PRONUNCIATION & FLUENCY');b.text('Прослушайте модель аудио из урока. Повторите 3 раза: сначала медленно, затем естественно. Отметьте паузы и слова, на которых вы задерживаетесь.');b.text(u['model'],12);b.lines(3);b.end()
 b.start(u,'07 / Handwriting & recall');b.text('Образцы печатные, не связная каллиграфия. Пишите аккуратно, без напряжения. Вторую руку тренируйте по желанию.',10)
 for w in u['words'][::4]:b.text(w['en'],19,True,space=0);b.label('Правая рука / Right hand');b.lines(1,13);b.label('Левая рука / Left hand');b.lines(1,13)
 b.label('Закройте образцы и воспроизведите пять слов.');b.lines(2,15);b.end()
 b.start(u,'08 / Speaking');b.label('TASK');b.text(u['speak'],14,True);b.label('PLAN');b.text('Подготовьте 3–5 ключевых слов. Скажите полный ответ вслух, не читая готовый текст. Повторите ответ с меньшим количеством пауз.');b.lines(4);b.label('SELF-CHECK');b.text('Отметьте: смысл понятен; предложения завершены; целевые слова употреблены правильно. Запишите одну трудность.');b.lines(4);b.label('TRANSFER');b.text('Повторите устное задание с другими именами, предметами, местами или временем.');b.lines(3);b.end()
 b.start(u,'09 / Writing & editing');b.label('WRITE WITHOUT A MODEL');b.text(u['write'],14,True);b.lines(8,24);b.label('EDIT');b.text('Проверьте заглавные буквы, порядок слов, глаголы, точность смысла и пунктуацию. Перепишите исправленный текст. Образец находится в отдельном ключе.');b.lines(7,22);b.end()
 b.start(u,'10 / Mastery & Feynman');b.label('ACTIVE RECALL');b.text('Вспомните английские слова без подсказки.');
 for w in u['words'][1::4]:b.text(w['ru']+'   __________________________________',11,space=6)
 b.label('EXPLAIN');b.text(u['feyn'],12);b.lines(4);b.label('TRANSFER');b.text('Напишите новое предложение с двумя словами урока, не копируя образец.');b.lines(3);b.label('REVIEW');b.text('Повторение: 1 день  □   3 дня  □   7 дней  □   14 дней  □   30 дней  □',10);b.end()
b.save()
k=Book(P/'English-Foundation-Answer-Key-10p.pdf','ANSWER KEY · Keep separate from workbook')
for u in units:
 k.start(u,'Answer key / '+str(u['id']));k.label('READING');
 for q,a in u['rq']:k.text(q+' — '+a,11)
 k.label('LISTENING TRANSCRIPT');k.text(u['listen'],12)
 for q,a in u['lq']:k.text(q+' — '+a,11)
 k.label('GRAMMAR');k.text('  /  '.join(a for q,a in u['gq']),12,True);k.label('ACTIVE RECALL');k.text(', '.join(w['en'] for w in u['words'][1::4]),12);k.label('MODEL WRITING');k.text(u['model'],12);k.label('SELF-ASSESSMENT');k.text('Пример — один из возможных ответов. Проверьте смысл, грамматику, словоупотребление и пунктуацию. Устные и свободные письменные ответы оцениваются преподавателем или самостоятельно.');k.end()
k.save()
# use legacy digital center as the base, then inject a new section and independent profile
old=(R/'english-curriculum/English-International-Curriculum.html').read_text()
s=old.replace('MASTER 1.5 · CURRICULUM DESIGN','MASTER 1.6 · FOUNDATION 2.0').replace('Рабочий пилот, не официальный курс Cambridge, Oxford или IELTS.','Первый интегрированный том готов: 10 уроков, 200 слов. Не официальный курс Cambridge, Oxford или IELTS.').replace('<button data-page="route">','<button data-page="foundation">Foundation 2.0</button><button data-page="route">',1)
section='''<section id="foundation" hidden><span class="tag">INTEGRATED FOUNDATION · LEVEL 01</span><h2>10 комплексных уроков / 200 слов</h2><p>Первый том. Для остальных 19 уровней сохранён план. <a href="English-International-Foundation-100p.pdf">Тетрадь 100 стр.</a> · <a href="English-Foundation-Answer-Key-10p.pdf">Отдельные ключи</a></p><div class="grid"><div class="tile"><small>Уроки с зачётом</small><div class="big" id="fpassed"></div></div><div class="tile"><small>Последний ответ верный</small><div class="big" id="fknown"></div></div><div class="tile"><small>Слова к повторению</small><div class="big" id="fdue"></div></div></div><label>Урок<select id="funit"></select></label><div class="nav" id="ftabs"></div><div id="fcontent"></div><p id="fmsg" role="status" class="result"></p><details><summary>Резервная копия Foundation 2.0</summary><p>Профиль нового тома отдельно от предыдущего пилота. Экспортируйте оба профиля при переносе.</p><button id="fexport">Экспорт JSON</button><label>Импорт JSON<input type="file" id="fimport" accept=".json"></label></details></section>'''
s=s.replace('<section id="route">',section+'<section id="route">',1)
s=s.replace('</body>', '<script type="application/json" id="foundation-data">'+json.dumps({'units':units,'audio':audio},ensure_ascii=False).replace('</','<\\/')+'</script><script>'+ (P/'foundation.js').read_text()+'</script></body>')
(P/'English-International-Foundation-2.0.html').write_text(s)
