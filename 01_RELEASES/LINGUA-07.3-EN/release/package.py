from pathlib import Path
import zipfile,hashlib,copy,re
P=Path(__file__).parent;root=P.parent
names=['Lingua-Studio-7.3-English.html','English-Level-04-100p.pdf','English-Level-04-Error-Clinic-20p.pdf','Phrase-Bank-160.csv','Diagnostic-Keys-04.txt','README-1.3.md','level4.json','lessons.txt','diagnostic.txt','clinic.txt','build_data.py','build_pdf.py','build_supplement.py','build_app.py','phrases.js','test_13.py','package.py','test-results-1.3.txt','app-preview.png','app-mobile.png','preview-001.png','preview-002.png','preview-003.png','preview-004.png','preview-005.png','preview-100.png','clinic-001.png','clinic-020.png','previous/Lingua-Studio-7.2-English.html']
files={n:(P/n).read_bytes() for n in names}
for n in ['regression/test_12.py','regression/test-results-1.2.txt','regression/level3.json','regression/Frequency-10000.csv','regression/English-Level-03-100p.pdf','regression/older/test_11.py','regression/older/test_regression.py','regression/older/level2.json','regression/older/audio.json','regression/older/English-Level-02-100p.pdf','regression/older/regression-results.txt','regression/older/test-results-1.1.txt']:files[n]=(P/n).read_bytes()
with zipfile.ZipFile(root/'LINGUA-7.2-English-complete.zip') as z:
 assert z.testzip() is None
 for n in ['English-Level-01-100p.pdf','English-Level-02-100p.pdf','English-Level-03-100p.pdf','Frequency-10000.csv','Active-Vocabulary-200.csv','TextBlob-LICENSE.txt']:files[n]=z.read(n)
with zipfile.ZipFile(root/'LINGUA-7.3-English-complete.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n,b in files.items():z.writestr(n,b)
 z.write(root/'LINGUA-7.2-English-complete.zip','previous/LINGUA-7.2-English-complete.zip')
old=root/'LINGUA-STUDIO-MASTER-1.3.zip';new=root/'LINGUA-STUDIO-MASTER-1.4.zip';prefix='01_RELEASES/LINGUA-07.3-EN/release/'
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new,'w',zipfile.ZIP_DEFLATED) as z:
 assert a.testzip() is None;hashes={}
 for info in a.infolist():
  b=a.read(info.filename);z.writestr(copy.copy(info),b);hashes[info.filename]=hashlib.sha256(b).hexdigest()
 for n,b in files.items():z.writestr(prefix+n,b);hashes[prefix+n]=hashlib.sha256(b).hexdigest()
 start=a.read('START-1.3.html').decode();start=start.replace('SNAPSHOT 1.3','SNAPSHOT 1.4',1)
 section=f'''<section class="note" style="border:2px solid #39785f"><div class="tag">CURRENT RELEASE / MASTER 1.4</div><h2>English Academy 1.3 · LINGUA 7.3</h2><p>Levels 01–04: 400 main workbook pages + 20-page extension, 160 new target expressions, 40 diagnostic tasks, 20 error repairs. 16 more levels planned.</p><p><a class="launch" href="{prefix}Lingua-Studio-7.3-English.html">Открыть новую академию</a></p><p><a href="{prefix}English-Level-04-100p.pdf">Level 04 PDF</a> · <a href="{prefix}English-Level-04-Error-Clinic-20p.pdf">Практикум</a> · <a href="{prefix}English-Level-03-100p.pdf">Level 03</a> · <a href="{prefix}English-Level-02-100p.pdf">Level 02</a> · <a href="{prefix}English-Level-01-100p.pdf">Level 01</a> · <a href="{prefix}Phrase-Bank-160.csv">Phrase bank</a> · <a href="{prefix}README-1.3.md">Методология</a></p></section>'''
 start=start.replace('<main>','<main>'+section,1);b=start.encode();z.writestr('START-1.4.html',b);hashes['START-1.4.html']=hashlib.sha256(b).hexdigest()
 b=b'MASTER 1.4: open START-1.4.html. Prior files unchanged. English 1.3: Level 04 completed. Level 05 next. See release README and tests.\n';z.writestr('READ-ME-FIRST-1.4.txt',b);hashes['READ-ME-FIRST-1.4.txt']=hashlib.sha256(b).hexdigest()
 z.writestr('03_MANAGEMENT/SHA256SUMS-1.4.txt',''.join(f'{h}  {n}\n' for n,h in sorted(hashes.items())))
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as z:
 assert z.testzip() is None;assert len(z.namelist())==len(set(z.namelist()));assert all(a.read(n)==z.read(n) for n in a.namelist());assert all(hashlib.sha256(z.read(n)).hexdigest()==h for n,h in hashes.items());assert all(n in z.namelist() for n in re.findall('href="('+re.escape(prefix)+'[^\"]+)"',z.read('START-1.4.html').decode()));msg=f'MASTER 1.4 ZIP CRC passed. All {len(a.namelist())} original entries byte-identical; {len(hashes)} SHA-256 checks passed; {len(z.namelist())} entries in new archive. New release links valid.';print(msg);(P/'master-validation.txt').write_text(msg+'\n')
with zipfile.ZipFile(root/'LINGUA-7.3-English-complete.zip') as z:assert z.testzip() is None
