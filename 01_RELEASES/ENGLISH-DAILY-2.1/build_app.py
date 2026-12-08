from pathlib import Path
import json,base64,subprocess,tempfile,concurrent.futures,re,shutil
P=Path(__file__).parent;R=P.parent; A=P/'audio'; U=json.loads((P/'units.json').read_text());
def synth(text,voice,out):
 with tempfile.TemporaryDirectory() as td:
  wav=Path(td)/'a.wav';subprocess.run(['espeak','-v',voice,'-s','138','-w',str(wav),text],check=True,stderr=subprocess.DEVNULL);subprocess.run(['ffmpeg','-loglevel','error','-y','-i',str(wav),'-af','loudnorm=I=-19:TP=-2:LRA=11','-b:a','48k',str(out)],check=True)
def data(f):return 'data:audio/mpeg;base64,'+base64.b64encode(f.read_bytes()).decode()
def word(w):
 f=A/(w['id']+'.mp3');synth(w['en'],'en-gb',f);return w['id'],data(f)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e:clips=dict(e.map(word,[w for u in U for w in u['words']]))
for u,line in zip(U,(P/'dialogues.txt').read_text().splitlines()):
 a=line.split('|');u['lines']=[v[3:] for v in a[:4]];u['questions']=[a[i:i+2] for i in range(4,10,2)];u['prompt']=u['speak']
 with tempfile.TemporaryDirectory() as td:
  td=Path(td);parts=[]
  for j,l in enumerate(u['lines']):
   f=td/f'{j}.mp3';synth(l,'en-gb' if j%2==0 else 'en-us',f);parts.append(f)
  (td/'list.txt').write_text(''.join("file '"+str(x)+"'\n" for x in parts));out=A/f'dialogue-{u["id"]:02}.mp3';subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(td/'list.txt'),'-c','copy',str(out)],check=True)
 u['avAudio']=data(out)
obj={'units':U,'clips':clips};(P/'av-data.json').write_text(json.dumps(obj,ensure_ascii=False))
# Use preserved 2.0.1 as base and add isolated level 2 sections, not a replacement.
old=(R/'english21-av/English-Foundation-2.0.1-AV.html').read_text()
section=re.search(r'<section id="foundation" hidden>.*?</section>',old,re.S).group()
section=section.replace('INTEGRATED FOUNDATION · LEVEL 01','INTEGRATED DAILY LIFE · LEVEL 02').replace('10 комплексных уроков / 200 слов','Daily Life · 10 комплексных уроков / 200 новых слов').replace('Первый том. Для остальных 19 уровней сохранён план.','Второй том, накопительная цель 400 слов.').replace('English-International-Foundation-100p.pdf','English-International-Level-02-100p.pdf').replace('English-Foundation-Answer-Key-10p.pdf','English-Level-02-Answer-Key-10p.pdf').replace('Foundation 2.0','Daily Life 2.1').replace('id="foundation"','id="daily2"')
js=(R/'english20/foundation.js').read_text().replace('lingua.en.foundation.v2','lingua.en.daily.v21').replace('lingua-foundation-2.0.json','lingua-daily-2.1.json').replace('foundation-data','daily2-data').replace('[data-page="foundation"]','[data-page="daily2"]')
# Scope every ID, data selector and dataset property to level 2.
ids=set(re.findall(r'id="(f\w+)"',section+js)); ids.update(['fdraft','frevision','fexplain'])
for name in sorted(ids,key=len,reverse=True):
 section=re.sub(r'\b'+re.escape(name)+r'\b','d2_'+name,section);js=re.sub(r'\b'+re.escape(name)+r'\b','d2_'+name,js)
js=js.replace("el('f'+k)","el('d2_f'+k)")
js=js.replace('data-ftab','data-d2ftab').replace('dataset.ftab','dataset.d2ftab').replace('data-answer','data-d2answer').replace('dataset.answer','dataset.d2answer').replace('data-say','data-d2say').replace('dataset.say','dataset.d2say')
# Add voice-independent audio to the 10 main passages and link to the dedicated AV lab.
F={'units':[{k:v for k,v in u.items() if k!='avAudio'} for u in U],'audio':{str(u['id']):data(A/f'unit-{u["id"]:02}.mp3') for u in U}}
# Adapt AV HTML and script with an independent namespace, preserving old module.
av=(R/'english21-av/extension.html').read_text().replace('ENGLISH 2.0.1 / AUDIO & SPEECH STUDIO','ENGLISH 2.1 / DAILY LIFE AUDIO & SPEECH').replace('Три независимые лаборатории. Прежний курс и его профиль не изменены.','Десять новых диалогов и 200 слов. Профиль второго тома отдельный.').replace('<div id="avstudio">','<section id="avstudio" hidden>').replace('</div>\n<script id="avdata"','</section>\n<script id="avdata"')
avjs=(R/'english21-av/extension.js').read_text().replace('lingua.en.av.v1','lingua.en.daily.av.v21').replace('english-av-progress.json','english-daily-av-2.1.json').replace('Модель из Foundation','Модель из Daily Life')
avjs=re.sub(r'const launch=document.createElement\(\'button\'\);.*?appendChild\(launch\);','',avjs)
avjs=re.sub(r'\bav(?=[A-Za-z]|\b)','d2av',avjs).replace('lingua.en.daily.d2av.v21','lingua.en.daily.av.v21')
av=re.sub(r'\bav(?=[A-Za-z]|\b)','d2av',av)
# Rename data property avAudio as used in cloned module.
D={'units':[{('d2avAudio' if k=='avAudio' else k):v for k,v in u.items()} for u in U],'clips':clips}
# Prevent old and new speech recordings from retaining a stale recording on unit change.
# Existing module behavior is preserved; new module revokes URL and clears after navigation.
avjs=avjs.replace("stop();S.unit=+", "stop();if(recordURL){URL.revokeObjectURL(recordURL);recordURL=null}S.unit=+")
# Move only the new section into main before legacy app startup; scripts remain at the end.
avstyle=av.split('<section',1)[0];avsection='<section'+av.split('<section',1)[1].split('<script',1)[0]
old=old.replace('<nav class="nav" aria-label="Разделы">','<nav class="nav" aria-label="Разделы"><button data-page="daily2">Daily Life 2.1</button><button data-page="d2avstudio">Audio · Level 02</button>',1)
old=old.replace('<section id="foundation" hidden>',section+avsection+'<section id="foundation" hidden>',1)
old=old.replace('</head>',avstyle+'</head>',1).replace('<title>English International Curriculum</title>','<title>English 2.1 — Daily Life</title>',1)
old=old.replace('MASTER 1.6 · FOUNDATION 2.0','MASTER 1.8 · DAILY LIFE 2.1',1).replace('Первый интегрированный том готов: 10 уроков, 200 слов.','Два интегрированных тома: 20 уроков, 400 новых целевых слов.',1)
# Inform the legacy curriculum route that both levels now have workbooks.
old=old.replace('200 новых целевых слов · накопительная цель','200 новых целевых слов · накопительная цель',1)
extra='<script type="application/json" id="daily2-data">'+json.dumps(F,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+js+'</script><script id="d2avdata" type="application/json">'+json.dumps(D,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+avjs+'</script>'
(P/'English-International-2.1-Daily-Life.html').write_text(old.replace('</body>',extra+'</body>'))
(P/'daily.js').write_text(js);(P/'daily-av.js').write_text(avjs)
print('App built, 220 audio files:',len(list(A.glob('*.mp3'))))
