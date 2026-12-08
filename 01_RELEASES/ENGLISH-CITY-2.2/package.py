from pathlib import Path
import hashlib,zipfile,copy,re
P=Path(__file__).parent;R=P.parent;old=R/'LINGUA-STUDIO-MASTER-1.8.zip';new=R/'LINGUA-STUDIO-MASTER-1.9.zip';bundle=R/'ENGLISH-2.2-City-complete.zip';prefix='01_RELEASES/ENGLISH-CITY-2.2/'
prev=R/'ENGLISH-2.1-Daily-Life-complete.zip'
# Copy all old PDF targets used by the combined app; exact originals remain in earlier releases too.
with zipfile.ZipFile(prev) as z:
 for n in z.namelist():
  if n.startswith('english21/') and n.endswith('.pdf'):
   (P/Path(n).name).write_bytes(z.read(n))
files=[f for f in sorted(P.iterdir()) if f.is_file() and f.suffix in {'.html','.pdf','.csv','.txt','.md','.json','.py','.js','.png'}]+sorted((P/'audio').glob('*.mp3'))
# Skip intermediates and keep only representative previews.
files=[f for f in files if f.suffix!='.png' or f.name in {'app-preview.png','app-mobile.png','English-International-Level-03-100p-002.png','English-International-Level-03-100p-006.png','English-Levels-01-03-Cumulative-Exam-8p-001.png'}]
paths=[str(f.relative_to(P)) for f in files]
assert len(paths)==len(set(paths))
with zipfile.ZipFile(old) as a:
 assert a.testzip() is None
 prior=a.read('03_MANAGEMENT/SHA256SUMS-1.8.txt').decode().splitlines()
 for line in prior:
  h,n=line.split('  ',1);assert hashlib.sha256(a.read(n)).hexdigest()==h,n
 with zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
  hashes={}
  for info in a.infolist():
   d=a.read(info.filename);z.writestr(copy.copy(info),d);hashes[info.filename]=hashlib.sha256(d).hexdigest()
  for f,n in zip(files,paths):
   d=f.read_bytes();z.writestr(prefix+n,d);hashes[prefix+n]=hashlib.sha256(d).hexdigest()
  start=a.read('START-1.8.html').decode().replace('SNAPSHOT 1.8','SNAPSHOT 1.9',1)
  section=f'''<section class="note" style="border:2px solid #39785f"><h2>ENGLISH 2.2 — City, Services &amp; Transport</h2><p>30 integrated lessons across Levels 01–03; 600 teaching entries, 220 new synthetic audio clips, 162 new pages including answer keys and cumulative checkpoint.</p><p><a class="launch" href="{prefix}English-International-2.2-City.html">Открыть академию 2.2</a></p><p><a href="{prefix}English-International-Level-03-100p.pdf">Том 03</a> · <a href="{prefix}English-Level-03-Answer-Key-10p.pdf">Ключи</a> · <a href="{prefix}English-Level-03-AV-Practice-30p.pdf">Listening/Speaking/Spelling</a> · <a href="{prefix}English-Level-03-AV-Key-10p.pdf">Ключи AV</a> · <a href="{prefix}English-Levels-01-03-Cumulative-Exam-8p.pdf">Экзамен 01–03</a> · <a href="{prefix}English-Levels-01-03-Cumulative-Key-4p.pdf">Ответы</a> · <a href="{prefix}README.md">Инструкция</a></p></section>'''
  for n,d in [('START-1.9.html',start.replace('<main>','<main>'+section,1).encode()),('READ-ME-FIRST-1.9.txt',b'Open START-1.9.html. Previous releases unchanged.\n')]:z.writestr(n,d);hashes[n]=hashlib.sha256(d).hexdigest()
  z.writestr('03_MANAGEMENT/SHA256SUMS-1.9.txt',''.join(f'{v}  {k}\n' for k,v in sorted(hashes.items())))
 with zipfile.ZipFile(new) as z:
  assert z.testzip() is None;assert all(a.read(n)==z.read(n) for n in a.namelist());assert all(hashlib.sha256(z.read(n)).hexdigest()==v for n,v in hashes.items());print('Master:',len(a.namelist()),'unchanged;',len(z.namelist()),'total;',len(hashes),'manifest entries')
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 for f,n in zip(files,paths):z.write(f,'english22/'+n)
 z.write(prev,prev.name)
 with zipfile.ZipFile(old) as a:
  n='01_RELEASES/LINGUA-07.3-EN/release/Lingua-Studio-7.3-English.html';z.writestr(n.split('/',1)[1],a.read(n))
 z.writestr('START.html','<!doctype html><html lang="ru"><meta charset="utf-8"><title>ENGLISH 2.2</title><style>body{max-width:750px;margin:60px auto;font:18px system-ui;color:#173d32}a{color:#27694f}</style><h1>ENGLISH 2.2 — City, Services &amp; Transport</h1><p><a href="english22/English-International-2.2-City.html">Открыть академию</a></p><p><a href="english22/English-International-Level-03-100p.pdf">Том 03</a> · <a href="english22/English-Level-03-AV-Practice-30p.pdf">Аудиопрактикум</a> · <a href="english22/English-Levels-01-03-Cumulative-Exam-8p.pdf">Экзамен</a> · <a href="english22/README.md">Инструкция</a></p></html>')
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None;print('Bundle:',len(z.namelist()),'files')
