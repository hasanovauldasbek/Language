from pathlib import Path
import zipfile, hashlib, re, copy
P=Path(__file__).parent; R=P.parent
old=R/'LINGUA-STUDIO-MASTER-1.4.zip'; new=R/'LINGUA-STUDIO-MASTER-1.5.zip'; prefix='01_RELEASES/ENGLISH-CURRICULUM-2.0/'
files=['English-International-Curriculum.html','curriculum.json','vocabulary-pilot-20.csv','ROADMAP-RU.md','ENGLISH-INTERNATIONAL-ROADMAP.md','build.py','dashboard-template.html','test.py','test-results.txt','dashboard-preview.png','dashboard-mobile.png','package.py']
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
 assert a.testzip() is None
 for line in a.read('03_MANAGEMENT/SHA256SUMS-1.4.txt').decode().splitlines():
  h,n=line.split('  ',1);assert hashlib.sha256(a.read(n)).hexdigest()==h,n
 hashes={}
 for info in a.infolist():
  b=a.read(info.filename);z.writestr(copy.copy(info),b);hashes[info.filename]=hashlib.sha256(b).hexdigest()
 for n in files:
  b=(P/n).read_bytes();z.writestr(prefix+n,b);hashes[prefix+n]=hashlib.sha256(b).hexdigest()
 s=a.read('START-1.4.html').decode().replace('SNAPSHOT 1.4','SNAPSHOT 1.5',1)
 section=f'<section class="note" style="border:2px solid #39785f"><div class="tag">MASTER 1.5 / CURRICULUM DESIGN</div><h2>English International Academy 2.0 — учебный план и пилот</h2><p>20 целевых ступеней, 4000 планируемых слов, пилот 20 слов, дневник четырёх направлений и комплексный урок. Все четыре исторических тома сохранены; полная новая программа пока не реализована.</p><p><a class="launch" href="{prefix}English-International-Curriculum.html">Открыть учебный центр</a></p><p><a href="{prefix}ROADMAP-RU.md">План на русском</a> · <a href="{prefix}ENGLISH-INTERNATIONAL-ROADMAP.md">Техническая спецификация</a> · <a href="{prefix}test-results.txt">Проверки</a></p></section>'
 s=s.replace('<main>','<main>'+section,1)
 for n,b in [('START-1.5.html',s.encode()),('READ-ME-FIRST-1.5.txt',b'MASTER 1.5: open START-1.5.html. Curriculum planning/pilot release. All old files unchanged. Full 4000-word program and revised workbooks are planned, not completed.\n')]:z.writestr(n,b);hashes[n]=hashlib.sha256(b).hexdigest()
 z.writestr('03_MANAGEMENT/SHA256SUMS-1.5.txt',''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())))
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as z:
 assert z.testzip() is None;assert len(z.namelist())==len(set(z.namelist()));assert all(a.read(n)==z.read(n) for n in a.namelist());assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items());assert all(n in z.namelist() for n in re.findall('href="('+re.escape(prefix)+'[^\"]+)"',z.read('START-1.5.html').decode()));assert '01_RELEASES/LINGUA-07.3-EN/release/Lingua-Studio-7.3-English.html' in z.namelist();msg=f'MASTER 1.5: {len(a.namelist())} old files byte-identical; {len(hashes)} checksum entries verified; {len(z.namelist())} total files; archive CRC and new catalog links passed.';print(msg);(P/'master-validation.txt').write_text(msg+'\n')
