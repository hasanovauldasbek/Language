from pathlib import Path
import hashlib,zipfile,copy,json
P=Path(__file__).parent;R=P.parent;old=R/'LINGUA-STUDIO-MASTER-1.7.zip';new=R/'LINGUA-STUDIO-MASTER-1.8.zip';bundle=R/'ENGLISH-2.1-Daily-Life-complete.zip';prefix='01_RELEASES/ENGLISH-DAILY-2.1/'
files=['English-International-2.1-Daily-Life.html','English-International-Level-02-100p.pdf','English-Level-02-Answer-Key-10p.pdf','English-Level-02-AV-Practice-30p.pdf','English-Level-02-AV-Key-10p.pdf','English-Level-02-Checkpoint-4p.pdf','English-Level-02-Checkpoint-Key-2p.pdf','Daily-Life-Vocabulary-200.csv','words.txt','units.txt','units.json','dialogues.txt','av-data.json','build_workbook.py','build_app.py','build_av_workbook.py','daily.js','daily-av.js','checkpoint.txt','checkpoint.json','checkpoint.js','checkpoint.html','add_checkpoint.py','test.py','test-results.txt','README.md','package.py','app-preview.png','app-mobile.png']+[str(f.relative_to(P)) for f in sorted((P/'audio').glob('*.mp3'))]
# supply existing PDF/roadmap links from new HTML without modifying old releases
for f in ['English-International-Foundation-100p.pdf','English-Foundation-Answer-Key-10p.pdf']:
 (P/f).write_bytes((R/'english20'/f).read_bytes());files.append(f)
(P/'ENGLISH-INTERNATIONAL-ROADMAP.md').write_bytes((R/'english-curriculum/ENGLISH-INTERNATIONAL-ROADMAP.md').read_bytes());files.append('ENGLISH-INTERNATIONAL-ROADMAP.md')
with zipfile.ZipFile(old) as a:
 assert a.testzip() is None
 prior=a.read('03_MANAGEMENT/SHA256SUMS-1.7.txt').decode().splitlines()
 for line in prior:
  h,n=line.split('  ',1);assert hashlib.sha256(a.read(n)).hexdigest()==h,n
 print('Prior manifest checked:',len(prior))
 with zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
  h={}
  for info in a.infolist():
   d=a.read(info.filename);z.writestr(copy.copy(info),d);h[info.filename]=hashlib.sha256(d).hexdigest()
  for n in files:
   d=(P/n).read_bytes();z.writestr(prefix+n,d);h[prefix+n]=hashlib.sha256(d).hexdigest()
  start=a.read('START-1.7.html').decode().replace('SNAPSHOT 1.7','SNAPSHOT 1.8',1);section=f'''<section class="note" style="border:2px solid #39785f"><h2>ENGLISH 2.1 — Daily Life & Essential Vocabulary</h2><p>20 integrated lessons across levels 01–02; 400 teaching words, 220 new audio clips, 156 new pages including keys and final checkpoint.</p><p><a class="launch" href="{prefix}English-International-2.1-Daily-Life.html">Открыть академию 2.1</a></p><p><a href="{prefix}English-International-Level-02-100p.pdf">Том 02</a> · <a href="{prefix}English-Level-02-Answer-Key-10p.pdf">Ключи</a> · <a href="{prefix}English-Level-02-AV-Practice-30p.pdf">Listening/Speaking/Spelling</a> · <a href="{prefix}English-Level-02-AV-Key-10p.pdf">Ключи AV</a> · <a href="{prefix}English-Level-02-Checkpoint-4p.pdf">Контроль</a> · <a href="{prefix}English-Level-02-Checkpoint-Key-2p.pdf">Ключи контроля</a> · <a href="{prefix}README.md">Инструкция</a></p></section>'''
  for n,d in [('START-1.8.html',start.replace('<main>','<main>'+section,1).encode()),('READ-ME-FIRST-1.8.txt',b'Open START-1.8.html. Previous releases unchanged.\n')]:z.writestr(n,d);h[n]=hashlib.sha256(d).hexdigest()
  z.writestr('03_MANAGEMENT/SHA256SUMS-1.8.txt',''.join(f'{v}  {k}\n' for k,v in sorted(h.items())))
 with zipfile.ZipFile(new) as z:
  assert z.testzip() is None;assert all(a.read(n)==z.read(n) for n in a.namelist());assert all(hashlib.sha256(z.read(n)).hexdigest()==v for n,v in h.items());print('Master:',len(a.namelist()),'unchanged;',len(z.namelist()),'total;',len(h),'manifest entries')
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 for n in files:z.write(P/n,'english21/'+n)
 for directory,fs in [('english20',['foundation.js','Foundation-Vocabulary-200.csv','English-International-Foundation-2.0.html','English-International-Foundation-100p.pdf','English-Foundation-Answer-Key-10p.pdf','units.json']),('english21-av',['extension.html','extension.js','English-Foundation-2.0.1-AV.html','English-AV-Practice-30p.pdf','English-AV-Answer-Key-10p.pdf'])]:
  for f in fs:z.write(R/directory/f,directory+'/'+f)
 with zipfile.ZipFile(old) as a:
  n='01_RELEASES/LINGUA-07.3-EN/release/Lingua-Studio-7.3-English.html';z.writestr(n.split('/',1)[1],a.read(n))
 z.writestr('START.html','<!doctype html><meta charset="utf-8"><title>ENGLISH 2.1</title><h1>ENGLISH 2.1 — Daily Life</h1><p><a href="english21/English-International-2.1-Daily-Life.html">Открыть академию</a></p><p><a href="english21/English-International-Level-02-100p.pdf">Том 02</a> · <a href="english21/English-Level-02-AV-Practice-30p.pdf">Аудиопрактикум</a> · <a href="english21/README.md">Инструкция</a></p>')
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None;print('Bundle:',len(z.namelist()),'files')
