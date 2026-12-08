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
with zipfile.ZipFile(R/'ENGLISH-2.3-People-complete.zip') as z:
 old=z.read('english23/English-International-2.3-People.html').decode();js=z.read('english23/people.js').decode();avjs=z.read('english23/people-av.js').decode()
section=re.search(r'<section id="people4" hidden>.*?</section>',old,re.S).group();avsection=re.search(r'<section id="d4avstudio" hidden>.*?</section>',old,re.S).group()
def rename(s):
 for a,b in [('people4','grammar5'),('d4','d5'),('lingua.en.people.v23','lingua.en.grammar.v24'),('lingua.en.people.av.v23','lingua.en.grammar.av.v24'),('lingua-people-2.3','lingua-grammar-2.4'),('english-people-av-2.3','english-grammar-av-2.4'),('Level-04','Level-05'),('Level 04','Level 05'),('LEVEL 04','LEVEL 05'),('People & Plans 2.3','Everyday Grammar 2.4'),('People & Plans','Everyday Grammar'),('PEOPLE & PLANS','EVERYDAY GRAMMAR'),('ENGLISH 2.3','ENGLISH 2.4'),('Четвёртый том','Пятый том'),('четвёртого тома','пятого тома'),('800 учебных единиц','1000 учебных единиц'),('800 словарных единиц','1000 словарных единиц')]:s=s.replace(a,b)
 return s
section=rename(section);avsection=rename(avsection);js=rename(js);avjs=rename(avjs)
styles=''.join('<style>'+rename(x)+'</style>' for x in re.findall(r'<style>(.*?)</style>',old,re.S) if 'd4av' in x)
F={'units':[{k:v for k,v in u.items() if k!='avAudio'} for u in U],'audio':{str(u['id']):data(A/f'unit-{u["id"]:02}.mp3') for u in U}}
D={'units':[{('d5avAudio' if k=='avAudio' else k):v for k,v in u.items()} for u in U],'clips':clips}
old=old.replace('<nav class="nav" aria-label="Разделы">','<nav class="nav" aria-label="Разделы"><button data-page="grammar5">Everyday Grammar 2.4</button><button data-page="d5avstudio">Audio · Level 05</button>',1)
old=old.replace('<section id="people4" hidden>',section+avsection+'<section id="people4" hidden>',1)
old=old.replace('уровни 5–20 запланированы','пятый том доступен в Everyday Grammar 2.4; уровни 6–20 запланированы').replace('"cumulative": 1000, "status": "переход: прежний том сохранён"','"cumulative": 1000, "status": "готов: интегрированный том 05, Everyday Grammar 2.4"')
old=old.replace('</head>',styles+'</head>',1).replace('<title>English 2.3 — People & Plans</title>','<title>English 2.4 — Everyday Grammar</title>',1)
old=old.replace('MASTER 1.10 · PEOPLE & PLANS 2.3','MASTER 1.11 · EVERYDAY GRAMMAR 2.4',1).replace('Четыре интегрированных тома: 40 уроков, 800 целевых словарных единиц.','Пять интегрированных томов: 50 уроков, 1000 целевых словарных единиц.',1)
extra='<script type="application/json" id="grammar5-data">'+json.dumps(F,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+js+'</script><script id="d5avdata" type="application/json">'+json.dumps(D,ensure_ascii=False).replace('</','<\\/')+'</script><script>'+avjs+'</script><script>document.querySelector(\'[data-page="grammar5"]\').click();</script>'
(P/'English-International-2.4-Grammar.html').write_text(old.replace('</body>',extra+'</body>'))
(P/'grammar.js').write_text(js);(P/'grammar-av.js').write_text(avjs)
print('App built:',len(list(A.glob('*.mp3'))),'audio files')
