from pathlib import Path
import hashlib,zipfile,copy,re
P=Path(__file__).parent;R=P.parent;old=R/'LINGUA-STUDIO-MASTER-1.9.zip';new=R/'LINGUA-STUDIO-MASTER-1.10.zip';bundle=R/'ENGLISH-2.3-People-complete.zip';prefix='01_RELEASES/ENGLISH-PEOPLE-2.3/';prev=R/'ENGLISH-2.2-City-complete.zip'
with zipfile.ZipFile(prev) as z:
 for n in z.namelist():
  if n.startswith('english22/') and n.endswith('.pdf'):(P/Path(n).name).write_bytes(z.read(n))
# First-level audio booklets are referenced by old app and preserved elsewhere in master; copy if needed.
with zipfile.ZipFile(old) as a:
 for n in a.namelist():
  if n.endswith(('English-AV-Practice-30p.pdf','English-AV-Answer-Key-10p.pdf')) and not (P/Path(n).name).exists():(P/Path(n).name).write_bytes(a.read(n))
files=[f for f in sorted(P.iterdir()) if f.is_file() and f.suffix in {'.html','.pdf','.csv','.txt','.md','.json','.py','.js','.png'} and f.name!='prepare.py']+sorted((P/'audio').glob('*.mp3'))
paths=[str(f.relative_to(P)) for f in files];assert len(paths)==len(set(paths))
html=(P/'English-International-2.3-People.html').read_text();pdfs=set(re.findall(r'href="([^"<>]+\.pdf)"',html));assert all((P/x).exists() for x in pdfs),[x for x in pdfs if not (P/x).exists()]
section=f'''<section class="note" style="border:2px solid #39785f"><h2>ENGLISH 2.3 — People, Communication &amp; Plans</h2><p>40 integrated lessons across Levels 01–04; 800 teaching entries, 220 new synthetic audio clips, 158 new pages including answer keys and cumulative checkpoint.</p><p><a class="launch" href="{prefix}English-International-2.3-People.html">Открыть академию 2.3</a></p><p><a href="{prefix}English-International-Level-04-100p.pdf">Том 04</a> · <a href="{prefix}English-Level-04-Answer-Key-10p.pdf">Ключи</a> · <a href="{prefix}English-Level-04-AV-Practice-30p.pdf">Listening/Speaking/Spelling</a> · <a href="{prefix}English-Level-04-AV-Key-10p.pdf">Ключи AV</a> · <a href="{prefix}English-Levels-01-04-Cumulative-Exam-12p.pdf">Экзамен 01–04</a> · <a href="{prefix}English-Levels-01-04-Cumulative-Key-6p.pdf">Ответы</a> · <a href="{prefix}Vocabulary-Ledger-800.csv">Словарь 800</a> · <a href="{prefix}README.md">Инструкция</a></p></section>'''
with zipfile.ZipFile(old) as a:
 assert a.testzip() is None
 for line in a.read('03_MANAGEMENT/SHA256SUMS-1.9.txt').decode().splitlines():
  h,n=line.split('  ',1);assert hashlib.sha256(a.read(n)).hexdigest()==h,n
 with zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
  hashes={}
  for info in a.infolist():
   d=a.read(info.filename);z.writestr(copy.copy(info),d);hashes[info.filename]=hashlib.sha256(d).hexdigest()
  for f,n in zip(files,paths):
   d=f.read_bytes();z.writestr(prefix+n,d);hashes[prefix+n]=hashlib.sha256(d).hexdigest()
  start=a.read('START-1.9.html').decode().replace('SNAPSHOT 1.9','SNAPSHOT 1.10',1).replace('<main>','<main>'+section,1)
  for n,d in [('START-1.10.html',start.encode()),('READ-ME-FIRST-1.10.txt',b'Open START-1.10.html. Previous releases unchanged.\n')]:z.writestr(n,d);hashes[n]=hashlib.sha256(d).hexdigest()
  z.writestr('03_MANAGEMENT/SHA256SUMS-1.10.txt',''.join(f'{v}  {k}\n' for k,v in sorted(hashes.items())))
 with zipfile.ZipFile(new) as z:
  assert z.testzip() is None;assert all(a.read(n)==z.read(n) for n in a.namelist());assert all(hashlib.sha256(z.read(n)).hexdigest()==v for n,v in hashes.items());print('Master:',len(a.namelist()),'unchanged;',len(z.namelist()),'total;',len(hashes),'manifest entries')
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 for f,n in zip(files,paths):z.write(f,'english23/'+n)
 z.write(prev,prev.name)
 with zipfile.ZipFile(old) as a:
  n='01_RELEASES/LINGUA-07.3-EN/release/Lingua-Studio-7.3-English.html';z.writestr(n.split('/',1)[1],a.read(n))
 z.writestr('START.html','<!doctype html><html lang="ru"><meta charset="utf-8"><title>ENGLISH 2.3</title><style>body{max-width:750px;margin:60px auto;font:18px system-ui;color:#173d32}a{color:#27694f}</style><h1>ENGLISH 2.3 — People, Communication &amp; Plans</h1>'+section.replace(prefix,'english23/'))
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None;print('Bundle:',len(z.namelist()),'files')
