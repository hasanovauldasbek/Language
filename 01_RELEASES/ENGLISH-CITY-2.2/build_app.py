from pathlib import Path
import json,base64,subprocess,tempfile,concurrent.futures,re,zipfile
P=Path(__file__).parent; R=P.parent; A=P/'audio'; U=json.loads((P/'units.json').read_text())
def synth(text,voice,out):
 wav=subprocess.check_output(['espeak','-v',voice,'-s','135','--stdout',text]); subprocess.run(['ffmpeg','-threads','1','-loglevel','error','-y','-i','pipe:0','-af','loudnorm=I=-19:TP=-2:LRA=11','-b:a','48k',str(out)],input=wav,check=True)
def data(f):return 'data:audio/mpeg;base64,'+base64.b64encode(f.read_bytes()).decode()
def word(w):
 f=A/(w['id']+'.mp3');synth(w['en'],'en-gb',f);return w['id'],data(f)
with concurrent.futures.ThreadPoolExecutor(max_workers=8) as e:clips=dict(e.map(word,[w for u in U for w in u['words']]))
for u,line in zip(U,(P/'dialogues.txt').read_text().splitlines()):
 a=line.split('|');assert len(a)==10;u['lines']=[v[3:] for v in a[:4]];u['questions']=[a[i:i+2] for i in range(4,10,2)];u['prompt']=u['speak']
 with tempfile.TemporaryDirectory() as td:
  td=Path(td);parts=[]
  for j,l in enumerate(u['lines']):
   f=td/f'{j}.mp3';synth(l,'en-gb' if j%2==0 else 'en-us',f);parts.append(f)
  (td/'list.txt').write_text(''.join("file '"+str(x)+"'\n" for x in parts));out=A/f'dialogue-{u["id"]:02}.mp3';subprocess.run(['ffmpeg','-loglevel','error','-y','-f','concat','-safe','0','-i',str(td/'list.txt'),'-c','copy',str(out)],check=True)
 u['avAudio']=data(out)
(P/'av-data.json').write_text(json.dumps({'units':U,'clips':clips},ensure_ascii=False))
with zipfile.ZipFile(R/'ENGLISH-2.1-Daily-Life-complete.zip') as z:
 old=z.read('english21/English-International-2.1-Daily-Life.html').decode();js=z.read('english21/daily.js').decode();avjs=z.read('english21/daily-av.js').decode()
section=re.search(r'<section id="daily2" hidden>.*?</section>',old,re.S).group();avsection=re.search(r'<section id="d2avstudio" hidden>.*?</section>',old,re.S).group()
def rename(s):
 return s.replace('daily2','city3').replace('d2','d3').replace('lingua.en.daily.v21','lingua.en.city.v22').replace('lingua.en.daily.av.v21','lingua.en.city.av.v22').replace('lingua-daily-2.1','lingua-city-2.2').replace('english-daily-av-2.1','english-city-av-2.2').replace('Level-02','Level-03').replace('Level 02','Level 03').replace('LEVEL 02','LEVEL 03').replace('Daily Life 2.1','City & Services 2.2').replace('Daily Life','City & Services').replace('DAILY LIFE','CITY & SERVICES').replace('ENGLISH 2.1','ENGLISH 2.2').replace('Второй том, накопительная цель 400 слов.','Третий том, накопительная цель 600 учебных единиц.').replace('второго тома','третьего тома').replace('400 слов','600 словарных единиц')
section=rename(section);avsection=rename(avsection);js=rename(js);avjs=rename(avjs)
styles=''.join('<style>'+rename(x)+'</style>' for x in re.findall(r'<style>(.*?)</style>',old,re.S) if 'd2av' in x)
F={'units':[{k:v for k,v in u.items() if k!='avAudio'} for u in U],'audio':{str(u['id']):data(A/f'unit-{u["id"]:02}.mp3') for u in U}}
D={'units':[{('d3avAudio' if k=='avAudio' else k):v for k,v in u.items()} for u in U],'clips':clips}
old=old.replace('<nav class="nav" aria-label="Разделы">','<nav class="nav" aria-label="Разделы"><button data-page="city3">City & Services 2.2</button><button data-page="d3avstudio">Audio · Level 03</button>',1)
old=old.replace('<section id="daily2" hidden>',section+avsection+'<section id="daily2" hidden>',1)
old=old.replace('</head>',styles+'</head>',1).replace('<title>English 2.1 — Daily Life</title>','<title>English 2.2 — City & Services</title>',1)
old=old.replace('MASTER 1.8 · DAILY LIFE 2.1','MASTER 1.9 · CITY & SERVICES 2.2',1).replace('Два интегрированных тома: 20 уроков, 400 новых целевых слов.','Три интегрированных тома: 30 уроков, 600 целевых словарных единиц.',1)
extra='<script type="application/json" id="city3-data">'+json.dumps(F,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+js+'</script><script id="d3avdata" type="application/json">'+json.dumps(D,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+avjs+'</script><script>document.querySelector(\'[data-page="city3"]\').click();</script>'
(P/'English-International-2.2-City.html').write_text(old.replace('</body>',extra+'</body>'))
(P/'city.js').write_text(js);(P/'city-av.js').write_text(avjs)
print('App built:',len(list(A.glob('*.mp3'))),'audio files')
