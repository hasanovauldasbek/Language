from pathlib import Path
import zipfile,hashlib,copy,re
P=Path(__file__).parent; root=P.parent
names=['Lingua-Studio-7.2-English.html','English-Level-03-100p.pdf','Frequency-10000.csv','Active-Vocabulary-200.csv','TextBlob-LICENSE.txt','README-1.2.md','level3.json','lessons.txt','build_data.py','build_pdf.py','build_app.py','vocabulary.js','test_12.py','package.py','test-results-1.2.txt','app-preview.png','app-mobile.png','preview-001.png','preview-003.png','preview-099.png','preview-100.png','previous/Lingua-Studio-7.1-English.html']
files={n:(P/n).read_bytes() for n in names}
for n in ['test_11.py','test_regression.py','level2.json','audio.json','English-Level-02-100p.pdf','test-results-1.1.txt','regression-results.txt']:files['regression/'+n]=(P/'regression'/n).read_bytes()
with zipfile.ZipFile(root/'LINGUA-7.1-English-complete.zip') as z:
 for n in ['English-Level-01-100p.pdf','English-Level-02-100p.pdf']:files[n]=z.read(n)
 # Complete prior release as immutable ZIP within separate English package
files['previous/LINGUA-7.1-English-complete.zip']=(root/'LINGUA-7.1-English-complete.zip').read_bytes()
with zipfile.ZipFile(root/'LINGUA-7.2-English-complete.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n,b in files.items():z.writestr(n,b)
old=root/'LINGUA-STUDIO-MASTER-1.2.zip';new=root/'LINGUA-STUDIO-MASTER-1.3.zip';prefix='01_RELEASES/LINGUA-07.2-EN/release/'
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
 assert a.testzip() is None
 hashes={}
 for info in a.infolist():
  b=a.read(info.filename);z.writestr(copy.copy(info),b);hashes[info.filename]=hashlib.sha256(b).hexdigest()
 # prior snapshot already includes the old release; do not duplicate the nested zip inside master.
 for n,b in files.items():
  if n.endswith('complete.zip'):continue
  z.writestr(prefix+n,b);hashes[prefix+n]=hashlib.sha256(b).hexdigest()
 start=a.read('START-1.2.html').decode();start=start.replace('SNAPSHOT 1.2','SNAPSHOT 1.3',1)
 section=f'''<section class="note" style="border:2px solid #39785f"><div class="tag">CURRENT RELEASE / MASTER 1.3</div><h2>English Academy 1.2 · LINGUA 7.2</h2><p>Levels 01–03: 300 pages, phonetics, 200 active words and 10,000 ranked TextBlob word forms. 30 new diagnostic tasks. 17 more levels planned.</p><p><a class="launch" href="{prefix}Lingua-Studio-7.2-English.html">Открыть новую академию</a></p><p><a href="{prefix}English-Level-03-100p.pdf">Level 03 PDF</a> · <a href="{prefix}English-Level-02-100p.pdf">Level 02</a> · <a href="{prefix}English-Level-01-100p.pdf">Level 01</a> · <a href="{prefix}Frequency-10000.csv">Frequency CSV</a> · <a href="{prefix}README-1.2.md">Методология</a></p></section>'''
 start=start.replace('<main>','<main>'+section,1);b=start.encode();z.writestr('START-1.3.html',b);hashes['START-1.3.html']=hashlib.sha256(b).hexdigest()
 b=b'MASTER 1.3: open START-1.3.html. Prior files unchanged. English 1.2: Level 03 completed. Level 04 next. See release README and tests.\n';z.writestr('READ-ME-FIRST-1.3.txt',b);hashes['READ-ME-FIRST-1.3.txt']=hashlib.sha256(b).hexdigest()
 z.writestr('03_MANAGEMENT/SHA256SUMS-1.3.txt',''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())))
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as z:
 assert z.testzip() is None
 assert all(a.read(n)==z.read(n) for n in a.namelist())
 assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items())
 # Verify links in new start page that refer to new release.
 assert all(n in z.namelist() for n in re.findall('href="('+re.escape(prefix)+'[^\"]+)"',z.read('START-1.3.html').decode()))
 print('preserved',len(a.namelist()),'new total',len(z.namelist()),'checksums',len(hashes))
 (P/'master-validation.txt').write_text(f'MASTER 1.3 ZIP CRC passed. All {len(a.namelist())} original entries identical; {len(hashes)} SHA-256 checks passed; {len(z.namelist())} entries in new archive. New release links valid.\n')
with zipfile.ZipFile(root/'LINGUA-7.2-English-complete.zip') as z:assert z.testzip() is None
