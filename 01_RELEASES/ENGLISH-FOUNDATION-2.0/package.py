from pathlib import Path
import zipfile,hashlib,copy
P=Path(__file__).parent;R=P.parent
old=R/'LINGUA-STUDIO-MASTER-1.5.zip'; new=R/'LINGUA-STUDIO-MASTER-1.6.zip'; bundle=R/'ENGLISH-2.0-Foundation-complete.zip'; prefix='01_RELEASES/ENGLISH-FOUNDATION-2.0/'
names=['English-International-Foundation-2.0.html','English-International-Foundation-100p.pdf','English-Foundation-Answer-Key-10p.pdf','Foundation-Vocabulary-200.csv','words.txt','units.txt','units.json','foundation.js','build.py','test.py','test-results.txt','README.md','app-preview.png','app-mobile.png','workbook-002.png','workbook-009.png','package.py']+[str(p.relative_to(P)) for p in sorted((P/'audio').glob('*.mp3'))]
with zipfile.ZipFile(old) as a:
 assert a.testzip() is None
 with zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
  hashes={}
  for info in a.infolist():
   d=a.read(info.filename);z.writestr(copy.copy(info),d);hashes[info.filename]=hashlib.sha256(d).hexdigest()
  for n in names:
   d=(P/n).read_bytes();z.writestr(prefix+n,d);hashes[prefix+n]=hashlib.sha256(d).hexdigest()
  # copy roadmap into current release to resolve previous center link
  for n in ['ENGLISH-INTERNATIONAL-ROADMAP.md','ROADMAP-RU.md']:
   d=a.read('01_RELEASES/ENGLISH-CURRICULUM-2.0/'+n);z.writestr(prefix+n,d);hashes[prefix+n]=hashlib.sha256(d).hexdigest()
  start=a.read('START-1.5.html').decode().replace('SNAPSHOT 1.5','SNAPSHOT 1.6',1)
  section=f'<section class="note" style="border:2px solid #39785f"><div class="tag">MASTER 1.6 / FOUNDATION 2.0</div><h2>English International Foundation — первый интегрированный том</h2><p>100 страниц, 10 страниц ключей, 200 слов, 10 уроков и встроенное аудирование.</p><p><a class="launch" href="{prefix}English-International-Foundation-2.0.html">Открыть приложение</a></p><p><a href="{prefix}English-International-Foundation-100p.pdf">Тетрадь</a> · <a href="{prefix}English-Foundation-Answer-Key-10p.pdf">Ключи</a> · <a href="{prefix}README.md">Инструкция</a></p></section>'
  start=start.replace('<main>','<main>'+section,1)
  for n,d in [('START-1.6.html',start.encode()),('READ-ME-FIRST-1.6.txt',b'Open START-1.6.html. English Foundation 2.0 adds ten units, 200 words and workbook. All previous releases unchanged.\n')]:z.writestr(n,d);hashes[n]=hashlib.sha256(d).hexdigest()
  z.writestr('03_MANAGEMENT/SHA256SUMS-1.6.txt',''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())))
 with zipfile.ZipFile(bundle,'w',zipfile.ZIP_DEFLATED) as z:
  for n in names:z.write(P/n,'ENGLISH-FOUNDATION-2.0/'+n)
  for n in ['ENGLISH-INTERNATIONAL-ROADMAP.md','ROADMAP-RU.md']:z.writestr('ENGLISH-FOUNDATION-2.0/'+n,a.read('01_RELEASES/ENGLISH-CURRICULUM-2.0/'+n))
  prev='01_RELEASES/LINGUA-07.3-EN/release/'
  for n in ['Lingua-Studio-7.3-English.html','English-Level-01-100p.pdf','English-Level-02-100p.pdf','English-Level-03-100p.pdf','English-Level-04-100p.pdf','English-Level-04-Error-Clinic-20p.pdf']:
   z.writestr('LINGUA-07.3-EN/release/'+n,a.read(prev+n))
  z.writestr('START.txt','Open ENGLISH-FOUNDATION-2.0/English-International-Foundation-2.0.html. Previous academy is in LINGUA-07.3-EN/release/.')
 with zipfile.ZipFile(new) as z:
  assert z.testzip() is None and all(a.read(n)==z.read(n) for n in a.namelist())
  assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items());print(f'Master: {len(a.namelist())} previous entries unchanged, {len(z.namelist())} total.')
with zipfile.ZipFile(bundle) as z:assert z.testzip() is None
