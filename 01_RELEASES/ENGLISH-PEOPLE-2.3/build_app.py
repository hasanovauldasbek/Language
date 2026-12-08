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
with zipfile.ZipFile(R/'ENGLISH-2.2-City-complete.zip') as z:
 old=z.read('english22/English-International-2.2-City.html').decode();js=z.read('english22/city.js').decode();avjs=z.read('english22/city-av.js').decode()
section=re.search(r'<section id="city3" hidden>.*?</section>',old,re.S).group();avsection=re.search(r'<section id="d3avstudio" hidden>.*?</section>',old,re.S).group()
def rename(s):
 for a,b in [('city3','people4'),('d3','d4'),('lingua.en.city.v22','lingua.en.people.v23'),('lingua.en.city.av.v22','lingua.en.people.av.v23'),('lingua-city-2.2','lingua-people-2.3'),('english-city-av-2.2','english-people-av-2.3'),('Level-03','Level-04'),('Level 03','Level 04'),('LEVEL 03','LEVEL 04'),('City & Services 2.2','People & Plans 2.3'),('City & Services','People & Plans'),('CITY & SERVICES','PEOPLE & PLANS'),('ENGLISH 2.2','ENGLISH 2.3'),('Третий том, накопительная цель 600 учебных единиц.','Четвёртый том, накопительная цель 800 учебных единиц.'),('третьего тома','четвёртого тома'),('600 словарных единиц','800 словарных единиц')]:s=s.replace(a,b)
 return s
section=rename(section);avsection=rename(avsection);js=rename(js);avjs=rename(avjs)
styles=''.join('<style>'+rename(x)+'</style>' for x in re.findall(r'<style>(.*?)</style>',old,re.S) if 'd3av' in x)
F={'units':[{k:v for k,v in u.items() if k!='avAudio'} for u in U],'audio':{str(u['id']):data(A/f'unit-{u["id"]:02}.mp3') for u in U}}
D={'units':[{('d4avAudio' if k=='avAudio' else k):v for k,v in u.items()} for u in U],'clips':clips}
old=old.replace('<nav class="nav" aria-label="Разделы">','<nav class="nav" aria-label="Разделы"><button data-page="people4">People & Plans 2.3</button><button data-page="d4avstudio">Audio · Level 04</button>',1)
old=old.replace('<section id="city3" hidden>',section+avsection+'<section id="city3" hidden>',1)
old=old.replace('уровни 4–20 запланированы','четвёртый том доступен в People & Plans 2.3; уровни 5–20 запланированы').replace('"cumulative": 800, "status": "переход: прежний том сохранён"','"cumulative": 800, "status": "готов: интегрированный том 04, People & Plans 2.3"')
old=old.replace('</head>',styles+'</head>',1).replace('<title>English 2.2 — City & Services</title>','<title>English 2.3 — People & Plans</title>',1)
old=old.replace('MASTER 1.9 · CITY & SERVICES 2.2','MASTER 1.10 · PEOPLE & PLANS 2.3',1).replace('Три интегрированных тома: 30 уроков, 600 целевых словарных единиц.','Четыре интегрированных тома: 40 уроков, 800 целевых словарных единиц.',1)
extra='<script type="application/json" id="people4-data">'+json.dumps(F,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+js+'</script><script id="d4avdata" type="application/json">'+json.dumps(D,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+avjs+'</script><script>document.querySelector(\'[data-page="people4"]\').click();</script>'
(P/'English-International-2.3-People.html').write_text(old.replace('</body>',extra+'</body>'))
(P/'people.js').write_text(js);(P/'people-av.js').write_text(avjs)
print('App built:',len(list(A.glob('*.mp3'))),'audio files')
