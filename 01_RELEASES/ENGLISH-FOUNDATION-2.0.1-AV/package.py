from pathlib import Path
import hashlib,zipfile,copy
P=Path(__file__).parent;R=P.parent;old=R/'LINGUA-STUDIO-MASTER-1.6.zip';new=R/'LINGUA-STUDIO-MASTER-1.7.zip';bundle=R/'ENGLISH-2.0.1-Audio-Speech-complete.zip';prefix='01_RELEASES/ENGLISH-FOUNDATION-2.0.1-AV/'
names=['English-Foundation-2.0.1-AV.html','English-AV-Practice-30p.pdf','English-AV-Answer-Key-10p.pdf','README.md','test-results.txt','build.py','extension.html','extension.js','av-data.json','workbook.py','test.py','package.py','app-preview.png','app-mobile.png']+[str(f.relative_to(P)) for f in sorted((P/'audio').glob('*.mp3'))]
with zipfile.ZipFile(old) as a:
 assert a.testzip() is None
 with zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
  h={}
  for info in a.infolist():
   d=a.read(info.filename);z.writestr(copy.copy(info),d);h[info.filename]=hashlib.sha256(d).hexdigest()
  for n in names:
   d=(P/n).read_bytes();z.writestr(prefix+n,d);h[prefix+n]=hashlib.sha256(d).hexdigest()
  start=a.read('START-1.6.html').decode().replace('SNAPSHOT 1.6','SNAPSHOT 1.7',1);section=f'<section class="note" style="border:2px solid #39785f"><h2>ENGLISH 2.0.1 — Audio & Speech Studio</h2><p>10 новых диалогов, 200 аудиослов, Speaking, Spelling и 40 дополнительных страниц.</p><p><a class="launch" href="{prefix}English-Foundation-2.0.1-AV.html">Открыть приложение</a></p><p><a href="{prefix}English-AV-Practice-30p.pdf">Тетрадь</a> · <a href="{prefix}English-AV-Answer-Key-10p.pdf">Ключи</a> · <a href="{prefix}README.md">Инструкция</a></p></section>'
  for n,d in [('START-1.7.html',start.replace('<main>','<main>'+section,1).encode()),('READ-ME-FIRST-1.7.txt',b'Open START-1.7.html. Previous releases unchanged.\n')]:z.writestr(n,d);h[n]=hashlib.sha256(d).hexdigest()
  z.writestr('03_MANAGEMENT/SHA256SUMS-1.7.txt',''.join(f'{v}  {k}\n' for k,v in sorted(h.items())))
 with zipfile.ZipFile(new) as z:
  assert z.testzip() is None;assert all(a.read(n)==z.read(n) for n in a.namelist());assert all(hashlib.sha256(z.read(n)).hexdigest()==v for n,v in h.items());print('Master:',len(a.namelist()),'unchanged;',len(z.namelist()),'total')
with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
 for n in names:z.write(P/n,'english21-av/'+n)
 for n in ['English-International-Foundation-2.0.html','English-International-Foundation-100p.pdf','English-Foundation-Answer-Key-10p.pdf','units.json','Foundation-Vocabulary-200.csv']:z.write(R/'english20'/n,'english20/'+n)
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None
