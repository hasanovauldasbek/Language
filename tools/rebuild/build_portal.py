"""Assemble the offline course directory, PDF library and build status pages."""

import csv
import re
import shutil
from html import escape
from pathlib import Path
from urllib.parse import quote

from assemble_restored import EARLY_FOLDERS, KIT, RECOVERY, csv_rows, project_path, sha256


GROUPS = {
    'LINGUA-1-4': 'Прописи и письмо',
    'RUSSIAN': 'Русский',
    'UZBEK': 'Узбекский',
    'ENGLISH': 'Английский',
    'DAVLAT': 'DAVLAT PRO',
    'GRAMMAR': 'Grand Grammar',
}
EARLY_NAMES = ('Первая система', 'Диагностика и 100 уровней', 'Прописи обеими руками', 'Письменный тренажёр')
ENGLISH = (
    ('ENGLISH-CURRICULUM-2.0', 'Учебный план English International', 'English-International-Curriculum.html'),
    ('ENGLISH-FOUNDATION-2.0', '2.0 · First Contact', 'English-International-Foundation-2.0.html'),
    ('ENGLISH-FOUNDATION-2.0.1-AV', '2.0.1 · Audio & Speech', 'English-Foundation-2.0.1-AV.html'),
    ('ENGLISH-DAILY-2.1', '2.1 · Daily Life', 'English-International-2.1-Daily-Life.html'),
    ('ENGLISH-CITY-2.2', '2.2 · City & Transport', 'English-International-2.2-City.html'),
    ('ENGLISH-PEOPLE-2.3', '2.3 · People & Plans', 'English-International-2.3-People.html'),
    ('ENGLISH-GRAMMAR-2.4', '2.4 · Everyday Grammar', 'English-International-2.4-Grammar.html'),
)
RU = '01_RELEASES/LINGUA-05-RU/release/Lingua-Studio-5-Russian.html'
UZ = '01_RELEASES/LINGUA-06-UZ/release/Lingua-Studio-6-Uzbek.html'
DAVLAT = '01_RELEASES/DAVLAT-03/release/Davlat-Xizmati-PRO-3.html'
GRAMMAR = '01_RELEASES/GRAND-GRAMMAR-2.4.10/UNIFIED-GRAMMAR-2.4.10.html'
PILOT = 'workspace/english-foundation/index.html'
DIAGNOSTIC = 'workspace/lingua2/index.html'
ACTIVE_COURSES = {
    'RU': 'workspace/russian/Lingua-Studio-5-Russian.html',
    'UZ': 'workspace/uzbek/Lingua-Studio-6-Uzbek.html',
    'EN': 'workspace/english24/English-International-2.4-Grammar.html',
    'GR': 'workspace/grammar/UNIFIED-GRAMMAR-2.4.10.html',
}
NAV = (
    ('trainers', 'Тренажёры', 'START-ALL-LANGUAGES.html'),
    ('workbooks', 'Тетради', 'START-ALL-WORKBOOKS.html'),
    ('releases', 'Релизы', 'RELEASES.html'),
    ('status', 'Состояние', 'STATUS.html'),
)


def document_group(path):
    parts = path.split('/')
    if parts[0] == '00_FIRST_STEPS':
        return 'LINGUA-1-4', 'Ранние редакции' if 'EARLIER_REVISIONS' in parts else 'LINGUA 3–4'
    if parts[0] == '15_RECOVERED_REVISIONS':
        return parts[1], 'Ранние редакции'
    if parts[0] == 'recovered_originals':
        return 'ENGLISH', parts[2]
    release = parts[1]
    if release.startswith('DAVLAT'):
        return 'DAVLAT', release
    if release.startswith('GRAND-GRAMMAR'):
        return 'GRAMMAR', release
    if release == 'LINGUA-05-RU':
        return 'RUSSIAN', release
    if release == 'LINGUA-06-UZ':
        return 'UZBEK', release
    return 'ENGLISH', release


def collect_workbooks(root, catalog):
    books = []
    seen = set()
    for row in catalog:
        original = project_path(root, row['path'])
        digest = row['sha256']
        if digest in seen or sha256(original) != digest or original.stat().st_size != int(row['bytes']):
            raise ValueError(f'PDF catalog mismatch: {row["path"]}')
        seen.add(digest)
        group, edition = document_group(row['path'])
        # The digest prefix keeps different editions with the same filename distinct.
        directory = f'{edition}/{digest[:12]}' if edition == 'Ранние редакции' else edition
        relative = f'PRINT_WORKBOOKS/{group}/{directory}/{row["name"]}'
        target = project_path(root, relative)
        if target.exists():
            relative = f'PRINT_WORKBOOKS/{group}/{edition}/{digest[:12]}/{row["name"]}'
            target = project_path(root, relative)
        target.parent.mkdir(parents=True, exist_ok=True)
        with original.open('rb') as source, target.open('xb') as dest:
            shutil.copyfileobj(source, dest)
        books.append({
            'name': row['name'], 'group': group, 'edition': edition, 'pages': int(row['pages']),
            'pdf': relative, 'source': row['path'], 'sha256': digest,
        })
    books.sort(key=lambda row: (list(GROUPS).index(row['group']), row['edition'], row['name'].casefold(), row['sha256']))
    with (root / 'PRINT_WORKBOOKS' / 'CATALOG.csv').open('w', encoding='utf-8-sig', newline='') as stream:
        dest = csv.DictWriter(stream, fieldnames=('name', 'group', 'edition', 'pages', 'pdf', 'source', 'sha256'))
        dest.writeheader()
        dest.writerows(books)
    return books


def link(path, label, css='', new_tab=False, download=False):
    classes = f' class="{css}"' if css else ''
    target = ' target="_blank" rel="noopener"' if new_tab else ''
    save = ' download' if download else ''
    return f'<a href="{quote(path, safe="/")}"{classes}{target}{save}>{escape(label)}</a>'


def page(title, active, content, script=''):
    nav = '\n'.join(
        f'<a href="{path}"{" aria-current=page" if key == active else ""}>{label}</a>'
        for key, label, path in NAV
    )
    return f'''<!doctype html>
<html lang="ru">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} · LINGUA STUDIO</title>
  <link rel="stylesheet" href="site/main.css">
  {script}
</head>
<body>
  <a class="skip" href="#main">К содержанию</a>
  <header class="topbar"><div class="wrap topbar-inner">
    <a class="brand" href="START-ALL-LANGUAGES.html"><span class="mark" aria-hidden="true">L</span> LINGUA STUDIO</a>
    <nav aria-label="Разделы сайта">{nav}</nav>
  </div></header>
  <main class="wrap" id="main">
  {content}
  </main>
  <footer class="wrap footer">
    <span>LINGUA STUDIO · MASTER 1.21</span>
    <a href="START-CODEX.md">Работа над проектом</a>
  </footer>
</body>
</html>
'''


def home(book_count, *, active=False):
    courses = (
        ('RU', 'Русский', '12 уровней · Лексика, орфография и письмо', RU),
        ('UZ', 'Узбекский', '20 уровней · Латиница и кириллица', UZ),
        ('EN', 'English International', 'Уровни 1–5 · Аудио, словарь и практика', 'RELEASES.html#english'),
        ('GR', 'Grand Grammar', '25 курсов · Практика и экзамены', GRAMMAR),
        ('DP', 'Davlat Xizmati PRO', 'Документы, делопроизводство и кейсы', DAVLAT),
        ('AB', 'Прописи и письмо', 'Почерк обеими руками и письменная практика', 'START-ALL-LANGUAGES.html#first-steps'),
    )
    cards = '\n'.join(
        f'<a class="course" href="{quote(ACTIVE_COURSES.get(code, path) if active else path, safe="/#")}"><span class="course-code" aria-hidden="true">{code}</span>'
        f'<div><h3>{escape(title)}</h3><p>{escape(description)}</p></div><span class="arrow" aria-hidden="true">↗</span></a>'
        for code, title, description, path in courses
    )
    early = '\n'.join(
        f'<li>{link(DIAGNOSTIC if active and number == 2 else f"{folder}/release/Lingua-Studio-{number}.html", f"LINGUA {number}")}'
        f'<span>{title}</span></li>'
        for number, (folder, title) in enumerate(zip(EARLY_FOLDERS, EARLY_NAMES), 1)
    )
    start = link(PILOT, 'Начать My first day', 'button primary') if active else ''
    trainer_button = 'secondary' if active else 'primary'
    library = '' if active else link('START-ALL-WORKBOOKS.html', 'Все тетради', 'button secondary')
    return page('Языковой тренажёр', 'trainers', f'''
    <section class="hero" aria-labelledby="hero-title">
      <div class="hero-copy">
        <p class="hero-label">LINGUA STUDIO RESTORED</p>
        <h1 id="hero-title">Языковой<br>тренажёр</h1>
        <p class="hero-description">Русский, узбекский и английский. Упражнения, прописи и тетради для самостоятельной работы.</p>
        <div class="actions">
          {start}
          <a class="button {trainer_button}" href="#trainers">К тренажёрам <span aria-hidden="true">↓</span></a>
          {library}
        </div>
      </div>
      <a class="hero-visual" href="START-ALL-WORKBOOKS.html" aria-label="Открыть библиотеку из {book_count} PDF">
        <div class="paper-back" aria-hidden="true">
          <img src="03_HANDWRITING_3/release/check-06.png" alt="" width="300" height="420">
        </div>
        <div class="paper-front" aria-hidden="true">
          <img src="04_WRITING_LAB_4/release/final-example.png" alt="" width="300" height="420">
        </div>
        <span class="visual-caption">{book_count} PDF для печати <span aria-hidden="true">↗</span></span>
      </a>
    </section>
    <section class="section" id="trainers">
      <div class="section-head"><h2>Тренажёры</h2><a href="RELEASES.html">Все релизы <span aria-hidden="true">→</span></a></div>
      <div class="course-grid">{cards}</div>
    </section>
    <section class="section early" id="first-steps">
      <div class="section-head"><h2>Первые разработки</h2><a href="00_FIRST_STEPS/START-FIRST-STEPS.html">Исходные материалы <span aria-hidden="true">→</span></a></div>
      <ul class="early-list">{early}</ul>
    </section>
    ''')


def workbook_terms(row):
    name = row['name'].upper()
    terms = []
    if 'CYR' in name or row['group'] == 'RUSSIAN':
        terms.append('кириллица кирилл')
    elif 'LOT' in name or row['group'] in ('ENGLISH', 'GRAMMAR'):
        terms.append('латиница')
    level = re.search(r'LEVEL[- ]+(\d+)', name)
    if level:
        terms.append(f'уровень {int(level[1])}')
    if 'KEY' in name:
        terms.append('ключ ответы')
    if 'ARTICLE' in name or name.startswith('GRAMMAR-03-'):
        terms.append('артикли артиклям')
    if name.startswith(('ENGLISH-INTERNATIONAL-FOUNDATION-', 'ENGLISH-FOUNDATION-ANSWER-KEY-')):
        terms.append('Foundation 2.0 My first day')
    return ' '.join(terms)


def edition_section(editions):
    if not editions:
        return ''
    entries = []
    for row in editions:
        material = link(row['workbook'], f'Тетрадь PDF · {row["pages"]} стр.', new_tab=True)
        key = link(row['key'], f'Ключ PDF · {row["key_pages"]} стр.', new_tab=True)
        level, lesson = (int(part) for part in row['lesson'].split('.'))
        original = f'<a href="{quote(row["source"], safe="/")}#page={lesson}" target="_blank" rel="noopener">Исторический лист</a>'
        course = f'<a href="{ACTIVE_COURSES["RU"]}?lesson={level}.{lesson}">Открыть урок {level}.{lesson}</a>'
        entries.append(f'<article class="card"><h3>{escape(row["title"])}</h3>'
                       f'<p>{escape(row["course"])} · {escape(row["id"])} · {escape(row["version"])} · Пилот</p>'
                       f'<p>{material} · {key}</p><p>{course} · {original}</p></article>')
    registry = link('PRINT_WORKBOOKS/EDITIONS/CATALOG.csv', 'Реестр редакций CSV', download=True)
    return '<section id="editions" aria-labelledby="editions-title"><h2 id="editions-title">Новые редакции</h2>' + ''.join(entries) + f'<p>{registry}</p></section>'


def workbook_page(books, pages, editions=()):
    filters = ''.join(f'<option value="{group}">{label}</option>' for group, label in GROUPS.items())
    items = []
    for row in books:
        key = row['group']
        document = link(row['pdf'], row['name'], new_tab=True)
        source = link(row['source'], 'Источник', 'muted-link', new_tab=True)
        edition = row['edition']
        if edition == 'Ранние редакции':
            edition = f'{edition} · {row["sha256"][:8]}'
        items.append(
            f'<tr data-group="{key}" data-search="{escape(workbook_terms(row))}"><th scope="row">{document}<small>{escape(edition)}</small></th>'
            f'<td class="category">{GROUPS[key]}</td><td class="pages">{row["pages"]}</td><td class="source-cell">{source}</td></tr>'
        )
    formatted = f'{pages:,}'.replace(',', '\u202f')
    return page('Тетради для печати', 'workbooks', f'''
    <section class="page-heading">
      <h1>Тетради для печати</h1>
      <p>{len(books)} оригинальных PDF · {formatted} страниц с учётом разных редакций</p>
      <a class="text-link" href="PRINT_WORKBOOKS/CATALOG.csv" download>Скачать реестр CSV <span aria-hidden="true">↓</span></a>
    </section>
    {edition_section(editions)}
    <section aria-label="Каталог тетрадей">
      <div class="filters">
        <label for="query">Поиск по теме или названию<input type="search" id="query" placeholder="Например, уровень 1 кириллица"></label>
        <label for="group">Направление<select id="group"><option value="">Все направления</option>{filters}</select></label>
      </div>
      <p id="book-count" class="count" role="status">{len(books)} из {len(books)}</p>
      <div class="table-wrap">
        <table class="books-table">
          <thead><tr><th scope="col">PDF</th><th scope="col" class="category">Направление</th><th scope="col">Страниц</th><th scope="col" class="source-cell">Оригинал</th></tr></thead>
          <tbody>{''.join(items)}</tbody>
        </table>
        <p id="empty" class="empty" hidden>По этому запросу тетрадей нет.</p>
      </div>
    </section>
    ''', '<script src="site/workbooks.js" defer></script>')


def release_page(archives):
    early = [(title, f'{folder}/release/Lingua-Studio-{number}.html', f'LINGUA {number}')
             for number, (folder, title) in enumerate(zip(EARLY_FOLDERS, EARLY_NAMES), 1)]
    main = [('Русский', RU, '5.0'), ('Узбекский', UZ, '6.0')]
    main += [(f'Davlat Xizmati PRO {n}', f'01_RELEASES/DAVLAT-0{n}/release/Davlat-Xizmati-PRO{suffix}.html', f'{n}.0')
             for n, suffix in ((1, ''), (2, '-2'), (3, '-3'))]
    english = [(title, f'01_RELEASES/{folder}/{entry}', '') for folder, title, entry in ENGLISH]
    english += [(f'LINGUA {version} · Ранний английский', f'01_RELEASES/LINGUA-{version}-EN/release/Lingua-Studio-{version.removeprefix("0")}-English.html', '')
                for version in ('07', '07.1', '07.2', '07.3')]
    grammar = [('Grand Grammar 2.4.1', '01_RELEASES/GRAND-GRAMMAR-2.4.1/Grand-Grammar-Academy-2.4.1.html', '')]
    grammar += [(f'Grand Grammar 2.4.{n}', f'01_RELEASES/GRAND-GRAMMAR-2.4.{n}/START-GRAMMAR.html', '') for n in range(2, 10)]
    grammar.append(('Grand Grammar 2.4.10', GRAMMAR, '25 курсов'))
    sections = []
    for key, title, releases in (
        ('english', 'English International', english), ('grammar', 'Grand Grammar Academy', grammar),
        ('languages', 'Русский, узбекский и DAVLAT PRO', main), ('early', 'LINGUA 1–4', early),
    ):
        rows = ''.join(f'<li>{link(path, label)}<span>{escape(version)}</span></li>' for label, path, version in releases)
        sections.append(f'<section id="{key}" class="section"><h2>{title}</h2><ul class="release-list">{rows}</ul></section>')
    downloads = ''.join(
        f'<li>{link(f"recovered_originals/standalone-zips/{name}", name, download=True)}</li>' for name in archives
    )
    return page('Релизы', 'releases', f'''
    <section class="page-heading">
      <h1>Релизы</h1>
      <p>Ранние версии, языковые программы и выпуски Grand Grammar Academy.</p>
      <div class="pill-nav"><a href="#english">English International</a><a href="#grammar">Grand Grammar</a><a href="#languages">Русский, узбекский и DAVLAT</a><a href="#early">LINGUA 1–4</a></div>
    </section>
    <div class="release-grid">{''.join(sections)}</div>
    <details class="archive-downloads"><summary>Самостоятельные ZIP релизов ({len(archives)})</summary>
      <ul class="release-list" id="release-downloads">{downloads}</ul>
    </details>
    ''')


def status_page(state):
    master, inputs, originals = state['master'], state['input'], state['originals']
    missing = inputs['missing'] or master['missing'] or state['handoff']['missing'] or originals['missing']
    result = 'Частичное восстановление' if missing else 'Полное восстановление'
    details = ''
    if missing:
        archive_notes = ', '.join(f'<code>{escape(name)}</code>' for name in inputs['missing'])
        archive_notes = f'<p>В комплекте отсутствует {archive_notes}.</p>' if archive_notes else ''
        details = f'''<section class="status-note">
        <h2>{result}</h2>{archive_notes}
        <p>Ожидают восстановления {len(master['missing'])} пути MASTER 1.21, {len(state['handoff']['missing'])} оригинальных файлов передачи и {len(originals['missing'])} отдельных рабочих файлов.</p>
        <a href="02_EVIDENCE/MISSING-ORIGINALS.tsv" download>Реестр недостающих оригиналов ↓</a></section>'''
    standalone = originals['standalone']
    cards = (
        (f'{inputs["verified"]} / {inputs["verified"] + len(inputs["missing"])}', 'Архивов с совпадающим SHA-256'),
        (f'{master["verified"]} / {master["expected"]}', 'Файлов исторической базы'),
        (str(state['workspace']), 'Исходных файлов в workspace'),
        (str(state['workbooks']['unique']), 'Оригинальных PDF'),
        (str(standalone), 'Самостоятельных ZIP релизов'),
        (str(state['snapshots']), 'Карт исторических снимков'),
    )
    metrics = ''.join(f'<div><dt>{label}</dt><dd>{value}</dd></div>' for value, label in cards)
    return page('Состояние проекта', 'status', f'''
    <section class="page-heading"><h1>Состояние проекта</h1><p>Отчёт собранной копии MASTER 1.21 / ENGLISH 2.4.10.</p></section>
    <dl class="metrics">{metrics}</dl>
    {details}
    <section class="section">
      <div class="section-head"><h2>Управление проектом</h2></div>
      <ul class="release-list">
        <li><a href="STATUS.md">Отчёт сборки и команда проверки</a></li>
        <li><a href="02_EVIDENCE/LOCAL-BUILD.json">Результаты сверки, JSON</a></li>
        <li><a href="docs/04-ROADMAP-20.md">План на 20 этапов</a></li>
        <li><a href="docs/ARCHITECTURE.md">Архитектура и структура папок</a></li>
        <li><a href="16_RECOVERY_DOCUMENTATION/FILE-INVENTORY.csv" download>Исходный реестр файлов</a></li>
        <li><a href="16_RECOVERY_DOCUMENTATION/RECOVERY-REPORT.md">Исторический отчёт передачи</a></li>
      </ul>
    </section>
    ''')


def write_status(root, state):
    master, inputs, originals = state['master'], state['input'], state['originals']
    absent = ', '.join(f'`{n}`' for n in inputs['missing']) or 'нет'
    lines = [
        '# Состояние сборки LINGUA STUDIO', '',
        '| Проверка | Результат |', '| --- | --- |',
        f'| Части передачи с совпадающим размером и SHA-256 | {inputs["verified"]} из {inputs["verified"] + len(inputs["missing"])} |',
        f'| Отсутствующие части | {absent} |',
        f'| Файлы MASTER 1.21 с совпадающим SHA-256 | {master["verified"]} из {master["expected"]} |',
        f'| Исходные файлы workspace | {state["workspace"]} |',
        f'| Отдельные рабочие файлы | {originals["loose"]} восстановлено, {len(originals["missing"])} отсутствует |',
        f'| Отдельные ZIP релизов | {originals["standalone"]}, из них {originals["exact_zips"]} побайтных оригиналов. Содержимое {originals["entries"]} записей сверено |',
        f'| Уникальные PDF | {state["workbooks"]["unique"]}, {state["workbooks"]["pages"]} страниц с учётом редакций |',
        f'| Вложения и карты снимков | {state["attachments"]} записей вложений, {state["snapshots"]} карты |', '',
        '[Источники восстановленных путей](02_EVIDENCE/RECOVERED-PATHS.tsv) · [Недостающие оригиналы](02_EVIDENCE/MISSING-ORIGINALS.tsv) · [Отчёт JSON](02_EVIDENCE/LOCAL-BUILD.json)', '',
        '## Просмотр и повторная проверка', '',
        'Откройте [сайт](START-ALL-LANGUAGES.html). На Windows `OPEN-SITE.bat` запускает сайт через локальный HTTP для тренажёров, которым нужны браузерные разрешения или сетевые запросы к материалам.', '',
        'Из корня проекта запустите `python tools/check_site.py`. Скрипт проверяет точки входа портала, относительные ссылки и соответствие PDF каталогу. Проверки пользовательских сценариев и печати описаны в [плане](docs/04-ROADMAP-20.md).', '',
    ]
    (root / 'STATUS.md').write_text('\n'.join(lines), encoding='utf-8')


def build_portal(root, state, books):
    for name in ('START-ALL-WORKBOOKS.html', 'START-ALL-LANGUAGES.html', 'STATUS.md'):
        source = root / name
        if source.is_file():
            historical = root / '03_MANAGEMENT' / 'TRANSFER_ORIGINALS' / name
            historical.parent.mkdir(parents=True, exist_ok=True)
            source.rename(historical)

    overlay = KIT / 'project'
    for source in overlay.rglob('*'):
        if source.is_file():
            target = root / source.relative_to(overlay)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(source, target)

    (root / 'tools' / 'rebuild').mkdir()
    kit = root / 'tools' / 'rebuild'
    for name in ('assemble_restored.py', 'build_portal.py'):
        shutil.copyfile(KIT / name, kit / name)
    shutil.copytree(overlay, kit / 'project')

    homepage = home(len(books))
    archives = sorted(path.name for path in (root / 'recovered_originals' / 'standalone-zips').glob('*.zip'))
    files = {
        'index.html': homepage, 'START-ALL-LANGUAGES.html': homepage,
        'START-ALL-WORKBOOKS.html': workbook_page(books, state['workbooks']['pages']),
        'RELEASES.html': release_page(archives), 'STATUS.html': status_page(state),
    }
    for name, content in files.items():
        (root / name).write_text(content, encoding='utf-8')
    write_status(root, state)


def refresh_active_home(root):
    for entry in (*ACTIVE_COURSES.values(), PILOT, DIAGNOSTIC):
        if not (root / entry).is_file():
            raise FileNotFoundError(entry)
    books = csv_rows(root / 'PRINT_WORKBOOKS' / 'CATALOG.csv')
    html = '\n'.join(line.rstrip() for line in home(len(books), active=True).splitlines()) + '\n'
    for name in ('index.html', 'START-ALL-LANGUAGES.html'):
        (root / name).write_text(html, encoding='utf-8', newline='\n')
    editions = root / 'PRINT_WORKBOOKS' / 'EDITIONS' / 'CATALOG.csv'
    if editions.is_file():
        library = workbook_page(books, sum(int(book['pages']) for book in books), csv_rows(editions))
        library = '\n'.join(line.rstrip() for line in library.splitlines()) + '\n'
        (root / 'START-ALL-WORKBOOKS.html').write_text(library, encoding='utf-8', newline='\n')


if __name__ == '__main__':
    refresh_active_home(Path(__file__).resolve().parents[2])
