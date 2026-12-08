from pathlib import Path
import zipfile,hashlib,html,re,shutil,json
P=Path(__file__).resolve().parent; ROOT=P.parent
old=ROOT/'LINGUA-STUDIO-MASTER-1.12.zip'; new=ROOT/'LINGUA-STUDIO-MASTER-1.13.zip'; prefix='01_RELEASES/GRAND-GRAMMAR-2.4.2/'
parts=['Sentence Foundation','Noun Intelligence','Article Intelligence','Pronoun Intelligence','Quantifier Intelligence','Adjective Intelligence','Adverb Intelligence','Preposition Intelligence','Present Intelligence','Past Intelligence','Future Intelligence','Perfect Intelligence','Tense Integration','Verb Intelligence','Modal Intelligence','Question Intelligence','Passive Intelligence','Conditional Intelligence','Reported Speech','Infinitive & Gerund','Clause Intelligence','Complex Sentence','Advanced Grammar','Professional Grammar','Academic & IELTS Grammar']
apps=['part01/Grand-Grammar-Academy-2.4.1.html','part02/Grammar-02-Noun-Intelligence.html','part03/Grammar-03-Article-Intelligence.html']
books=['part01/Grammar-01-Sentence-Foundation-100p.pdf','part02/Grammar-02-Noun-Intelligence-100p.pdf','part03/Grammar-03-Article-Intelligence-100p.pdf']
css='''*{box-sizing:border-box}body{margin:0;background:#f4f6f2;color:#203833;font:16px/1.6 system-ui}header{background:#173b31;color:white;padding:32px max(24px,calc((100vw - 1100px)/2))}header p,header small{color:#c5dccf}h1{margin:4px 0;font-size:clamp(26px,4vw,40px)}main{max-width:1140px;margin:auto;padding:22px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(290px,100%),1fr));gap:14px}.tile{background:white;border:1px solid #d4dfd6;border-radius:14px;padding:19px}a{color:#245d49;overflow-wrap:anywhere}.btn{display:inline-block;background:#245d49;color:white;padding:9px 14px;text-decoration:none;border-radius:8px}.label{color:#567568;font-size:12px;letter-spacing:.08em}h2{margin:7px 0;font-size:21px}.bar{height:12px;background:#dae5dc;border-radius:10px;overflow:hidden}.bar span{display:block;width:12%;height:100%;background:#39785f}'''
items=[]
for i,title in enumerate(parts):
 num=f'{i+1:02}';content=f'<div class="label">PART {num} · '+('ДОСТУПНО' if i<3 else 'ПЛАН')+f'</div><h2>{html.escape(title)}</h2>'
 if i<3:content+=f'<p>10 уроков · 260 проверяемых заданий · 100 страниц + ключи</p><a class="btn" href="{apps[i]}">Открыть курс</a><p><a href="{books[i]}">Тетрадь</a> · <a href="part{num}/Grammar-{num}-Answer-Key-20p.pdf">Ключи</a></p>'
 else:content+='<p>100 страниц — запланировано</p>'
 items.append('<section class="tile">'+content+'</section>')
portal='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Grand Grammar Academy 2.4.2</title><style>'+css+'</style><header><small>LINGUA STUDIO / ENGLISH 2.4.2</small><h1>Grand Grammar Academy</h1><p>Три самостоятельных курса · единый центр запуска</p></header><main><section class="tile"><h2>300 / 2500 основных страниц</h2><div class="bar"><span></span></div><p>12% подготовлено · 780 проверяемых заданий в трёх частях. Прогресс обучения хранится отдельно для каждой части.</p><p><a href="GRAMMAR-ROADMAP.md">Дорожная карта</a> · <a href="README.md">Инструкция и ограничения</a></p></section><h2>25 учебных частей</h2><div class="grid">'+''.join(items)+'</div></main></html>'
(P/'START-GRAMMAR.html').write_text(portal)
# New copy of part 01 for links only, retain identical engine and state key.
f=P/apps[0];s=f.read_text();s=s.replace('<div><a class="btn" href=','<div><a class="btn" href="../START-GRAMMAR.html">Все части</a> <a class="btn" href=',1).replace('Части 02–25 пока запланированы. Доступен полный первый том.','Части 02–03 доступны через общий каталог. Части 04–25 запланированы.').replace('Часть 01 реализована. Следующие части не обозначаются как готовые.','Части 01–03 доступны через общий каталог. Остальные запланированы.').replace("i===0?'Доступно':'План'","i<3?'Доступно':'План'").replace("i===0?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':'<p class=\"muted\">100 страниц (план)</p>'","i===0?'<p>100 страниц · 10 уроков</p><button class=\"primary\" id=\"openPart\">Открыть</button>':i<3?'<p>100 страниц · 10 уроков</p><a href=\"'+['','../part02/Grammar-02-Noun-Intelligence.html','../part03/Grammar-03-Article-Intelligence.html'][i]+'\">Открыть часть</a>':'<p class=\"muted\">100 страниц (план)</p>'").replace('href="../../START-1.12.html"','href="../../../START-1.13.html"');f.write_text(s)
road='# GRAND GRAMMAR ACADEMY — план 25 томов\n\nБаза: MASTER 1.13 / ENGLISH 2.4.2. 300 основных страниц + 60 страниц ключей.\n\n| Релиз | Части | Статус |\n|---|---|---|\n|2.4.1|01 Sentence Foundation|Реализовано|\n|2.4.2|02 Nouns, 03 Articles|Реализовано|\n|2.4.3|04 Pronouns, 05 Quantifiers|Следующий этап|\n|2.4.4|06–08 Adjectives, Adverbs, Prepositions|План|\n|2.4.5|09–13 Tense Academy|План|\n|2.4.6|14–16 Verbs, Modals, Questions|План|\n|2.4.7|17–19 Passive, Conditionals, Reported Speech|План|\n|2.4.8|20–22 Infinitive & Gerund, Clauses, Complex Sentences|План|\n|2.4.9|23–25 Advanced, Professional, IELTS Grammar|План|\n|2.4.10|Полная интеграция и регрессионное тестирование|План|\n\n'
(P/'GRAMMAR-ROADMAP.md').write_text(road)
(P/'README.md').write_text('''# ENGLISH 2.4.2 — Noun & Article Intelligence

Распакуйте комплект целиком, откройте START-GRAMMAR.html. Три курса имеют самостоятельные профили. Экспортируйте резервные копии из каждого курса отдельно. У части 01 сохранена прежняя схема данных и ключ хранилища; при смене расположения файла браузер может не перенести данные автоматически — импортируйте прежнюю копию. Части 02 и 03 содержат идентификатор части в JSON. Импорт между этими частями отвергается. Прежние архивы не изменены.

Новые материалы: 20 тем, 200 основных страниц, 40 страниц ключей, 520 проверяемых заданий (460 тренировочных, 60 контрольных), 20 синтезированных MP3, 20 оригинальных учебных текстов, 20 устных и 20 письменных работ. Конструктор использует предложения из текстов для закрепления, часть редакторских заданий повторяет материал формы/контрастов. Это количество заданий, а не число уникальных грамматических правил. Проверка целевого ответа не охватывает все естественные варианты. Примеры авторские. Смешанные тренировки выбирают из готового банка, не генерируют ИИ. Свободная речь и письмо — самооценка. Реальные внешние аудио, микрофон, печать и Windows не проверены. Тесты: Chromium set_content с имитацией хранилища и выгрузки. Не официальный курс Cambridge / British Council.

Источники: https://dictionary.cambridge.org/grammar/british-grammar/nouns-uncountable-and-countable ; https://dictionary.cambridge.org/grammar/british-grammar/articles ; https://learnenglish.britishcouncil.org/free-resources/grammar/a1-a2/nouns-countable-uncountable ; https://learnenglish.britishcouncil.org/free-resources/grammar/a1-a2-grammar/articles-a-an-the .

Исходники: content.txt, prepare.py (использует базовые исходники 2.4.1), part02/build.py, part03/build.py, units.txt, app-template.html, curriculum.json, test.py. Python ReportLab, eSpeak, ffmpeg, Chromium/Playwright. Файлы PDF и HTML готовы; не требуется устанавливать зависимости для обучения.
''')
for path in apps+books+[f'part{i:02}/Grammar-{i:02}-Answer-Key-20p.pdf' for i in range(1,4)]:assert (P/path).is_file(),path
# standalone bundle includes generated sources and assets; preserve original part01 separately in master.
files=[f for f in P.rglob('*') if f.is_file() and not '__pycache__' in f.parts]
with zipfile.ZipFile(ROOT/'ENGLISH-2.4.2-Grand-Grammar-Parts-01-03.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in files:z.write(f,f.relative_to(P).as_posix())
with zipfile.ZipFile(ROOT/'ENGLISH-2.4.2-Grand-Grammar-Parts-01-03.zip') as z:assert z.testzip() is None
# copy previous ZIP then append a versioned branch and catalog, no replacement
shutil.copyfile(old,new)
with zipfile.ZipFile(old) as zo:
 oldnames=zo.namelist();assert len(set(oldnames))==len(oldnames);oldmeta={i.filename:(i.CRC,i.file_size) for i in zo.infolist()};assert zo.testzip() is None
 start=zo.read('START-1.12.html').decode().replace('1.12','1.13')
 # create new catalog (don't change historical targets)
 start='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>LINGUA MASTER 1.13</title><style>'+css+'</style><header><small>MASTER LIBRARY / SNAPSHOT 1.13</small><h1>LINGUA STUDIO</h1><p>Grand Grammar Academy · Parts 01–03</p></header><main><section class="tile"><h2>ENGLISH 2.4.2</h2><p>Три самостоятельных грамматических курса; 300 основных страниц + 60 ключей.</p><a class="btn" href="'+prefix+'START-GRAMMAR.html">Открыть Grammar Academy</a></section><section class="tile"><h2>Все прежние академии</h2><p>Полный каталог MASTER 1.12 и все более ранние версии.</p><a class="btn" href="START-1.12.html">Исторический каталог</a></section></main></html>'
with zipfile.ZipFile(new,'a',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for f in files:z.write(f,prefix+f.relative_to(P).as_posix())
 z.writestr('START-1.13.html',start);z.writestr('03_MANAGEMENT/GRAMMAR-ROADMAP-1.13.md',road)
 # manifest full hash of each file (not manifest itself)
 hashes=[]
 for n in z.namelist():hashes.append(hashlib.sha256(z.read(n)).hexdigest()+'  '+n)
 z.writestr('03_MANAGEMENT/SHA256SUMS-1.13.txt','\n'.join(hashes)+'\n')
with zipfile.ZipFile(old) as a,zipfile.ZipFile(new) as b:
 assert b.testzip() is None
 assert all(hashlib.sha256(a.read(n)).digest()==hashlib.sha256(b.read(n)).digest() for n in oldnames)
 print('Master:',len(b.namelist()),'files; unchanged',len(oldnames),'size',new.stat().st_size)
 for h in hashes:
  sha,n=h.split('  ',1);assert hashlib.sha256(b.read(n)).hexdigest()==sha
 print('hashes verified',len(hashes))
