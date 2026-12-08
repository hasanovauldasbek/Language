from pathlib import Path
import zipfile,hashlib,shutil
P=Path(__file__).resolve().parent; R=P.parent
old=R/'LINGUA-STUDIO-MASTER-1.20.zip';new=R/'LINGUA-STUDIO-MASTER-1.21.zip';base=R/'ENGLISH-2.4.9-Grand-Grammar-Parts-01-25.zip';out=R/'ENGLISH-2.4.10-Unified-Grammar-Complete.zip';prefix='01_RELEASES/GRAND-GRAMMAR-2.4.10/'
add=['UNIFIED-GRAMMAR-2.4.10.html','unified-template.html','unified.js','unified-catalog.json','build-unified.py','regression-2410.py','test-unified.py','serve-grammar.py','START-WINDOWS.bat','README-2.4.10.md','GRAMMAR-ROADMAP-2.4.10.md','REGRESSION-COURSES.txt','REGRESSION-LABS.txt','UNIFIED-TESTS.txt','SERVER-TEST.txt','package-2410.py','unified-preview.png','unified-catalog-preview.png','unified-graph-preview.png','unified-analytics-preview.png','unified-exam-preview.png','unified-mobile-preview.png']
# Use original standalone archive bytes, not outputs rewritten by fresh test suites.
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for n in a.namelist():z.writestr('START-GRAMMAR-2.4.9.html' if n=='START-GRAMMAR.html' else n,a.read(n))
 for f in add:z.write(P/f,f)
 z.write(P/'START-GRAMMAR-2410.html','START-GRAMMAR.html')
with zipfile.ZipFile(base) as a,zipfile.ZipFile(out) as z:
 assert z.testzip() is None
 assert len(z.namelist())==len(set(z.namelist()))
 for n in a.namelist():assert hashlib.sha256(a.read(n)).digest()==hashlib.sha256(z.read('START-GRAMMAR-2.4.9.html' if n=='START-GRAMMAR.html' else n)).digest(),n
 print('Standalone original files preserved:',len(a.namelist()),flush=True); standalone_count=len(z.namelist())
start=f'''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LINGUA STUDIO MASTER 1.21</title><style>body{{font:16px/1.6 system-ui;margin:0;background:#f2f5f1;color:#203833}}header{{background:#173b31;color:white;padding:32px 6vw}}main{{max-width:1000px;margin:auto;padding:22px}}section{{background:white;border:1px solid #d4dfd6;border-radius:14px;padding:22px;margin-bottom:16px}}a{{color:#245d49}}a.btn{{display:inline-block;background:#245d49;color:white;padding:12px 18px;border-radius:8px;text-decoration:none}}</style><header><small>UNIFIED MASTER PROJECT</small><h1>LINGUA STUDIO MASTER 1.21</h1><p>Grand Grammar Academy 2.4.10</p></header><main><section><h2>Единая грамматическая академия</h2><p>25 частей, 250 уроков, 6 лабораторий, 2500 основных страниц + 500 ключей. Единый кабинет, прогресс, маршрут, экзамен, резервная копия.</p><a class="btn" href="{prefix}START-GRAMMAR.html">Открыть ENGLISH 2.4.10</a><p><a href="{prefix}README-2.4.10.md">Инструкция по запуску и переносу</a></p></section><section><h2>Исторические академии</h2><p>Все предыдущие версии, русская и узбекская академии, DAVLAT XIZMATI PRO и международная программа сохранены.</p><a href="START-1.20.html">Открыть предыдущий MASTER 1.20</a></section></main></html>'''
with zipfile.ZipFile(old) as a:
 oldhash={n:hashlib.sha256(a.read(n)).hexdigest() for n in a.namelist()};assert len(oldhash)==len(a.namelist())==4786
 # verify original manifest too
 manifest=a.read('03_MANAGEMENT/SHA256SUMS-1.20.txt').decode().splitlines();assert len(manifest)==4785
 assert all(oldhash[n]==h for h,n in (line.split('  ',1) for line in manifest))
shutil.copyfile(old,new)
with zipfile.ZipFile(new,'a',zipfile.ZIP_DEFLATED,compresslevel=5) as z,zipfile.ZipFile(out) as a:
 for n in a.namelist():z.writestr(prefix+n,a.read(n))
 z.writestr('START-1.21.html',start);z.write(P/'GRAMMAR-ROADMAP-2.4.10.md','03_MANAGEMENT/GRAMMAR-ROADMAP-1.21.md')
 hashes={n:hashlib.sha256(z.read(n)).hexdigest() for n in z.namelist()};assert len(hashes)==len(z.namelist());assert all(hashes[n]==h for n,h in oldhash.items())
 z.writestr('03_MANAGEMENT/SHA256SUMS-1.21.txt','\n'.join(h+'  '+n for n,h in hashes.items())+'\n')
with zipfile.ZipFile(new) as z:
 assert len(z.namelist())==len(set(z.namelist()));m=z.read('03_MANAGEMENT/SHA256SUMS-1.21.txt').decode().splitlines();assert len(m)==len(hashes);assert all(hashlib.sha256(z.read(n)).hexdigest()==h for h,n in (x.split('  ',1) for x in m));assert prefix+'UNIFIED-GRAMMAR-2.4.10.html' in z.namelist();assert 'START-1.21.html' in z.namelist();count=len(z.namelist())
report=f'Standalone archive: {standalone_count} files; bytes: {out.stat().st_size}; all 674 prior standalone file bytes preserved (old launcher renamed); ZIP CRC OK.\nMaster: {count} files; bytes: {new.stat().st_size}; {len(oldhash)}/{len(oldhash)} prior entries unchanged (SHA-256), old manifest verified; {len(hashes)} SHA-256 entries verified on independent re-open; unique paths.\n'
(P/'MASTER-VALIDATION.txt').write_text(report);print(report,flush=True)
