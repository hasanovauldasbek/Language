"""Stage the public lesson, workbook catalog and printable book previews."""

import argparse
import csv
from hashlib import sha256
from html import escape
from pathlib import Path
from shutil import copyfile
from string import Template
from struct import unpack
import subprocess


ROOT = Path(__file__).resolve().parents[1]
LESSON = ROOT / 'workspace' / 'english-foundation'
FOUNDATION = Path('01_RELEASES/ENGLISH-FOUNDATION-2.0')
AUDIO_STUDIO = Path('01_RELEASES/ENGLISH-FOUNDATION-2.0.1-AV')
WORKBOOK = FOUNDATION / 'English-International-Foundation-100p.pdf'
KEY = FOUNDATION / 'English-Foundation-Answer-Key-10p.pdf'
EDITIONS = Path('PRINT_WORKBOOKS/EDITIONS')
ASSETS = (
    WORKBOOK, KEY, AUDIO_STUDIO / 'English-AV-Answer-Key-10p.pdf',
    AUDIO_STUDIO / 'audio' / 'dialogue-01.mp3',
)


def render_pages(pdf, last_page, prefix):
    subprocess.run([
        'pdftoppm', '-f', '1', '-l', str(last_page), '-scale-to', '1684', '-png',
        str(pdf), str(prefix),
    ], check=True)
    images = sorted(prefix.parent.glob(f'{prefix.name}-*.png'))
    if len(images) != last_page:
        raise ValueError(f'{pdf.name}: expected {last_page} page images, found {len(images)}')
    return images


def page_preview(image, output, label, lazy=True):
    with image.open('rb') as stream:
        width, height = unpack('>II', stream.read(24)[16:24])
    path = image.relative_to(output).as_posix()
    loading = ' loading="lazy"' if lazy else ''
    return (f'<a href="{path}" target="_blank" rel="noopener" aria-label="{label}, открыть крупнее">'
            f'<img src="{path}" width="{width}" height="{height}" alt="{label}"{loading}></a>')


def write_workbook(output, name, workbook, key, page_count, key_count, title, course, return_to):
    page_dir = output / (Path(name).stem + '-pages')
    page_dir.mkdir()
    pages = render_pages(output / workbook, page_count, page_dir / 'workbook')
    keys = render_pages(output / key, key_count, page_dir / 'key')
    page_links = []
    previews = []
    for number, image in enumerate(pages, 1):
        label = f'Страница {number}'
        page_links.append(f'<a href="#page-{number}" aria-label="{label}">{number}</a>')
        preview = page_preview(image, output, label, lazy=number > 1)
        previews.append(f'<figure id="page-{number}"><figcaption>{label}</figcaption>{preview}</figure>')
    template = Template((LESSON / 'workbook.template.html').read_text(encoding='utf-8'))
    html = template.substitute(
        title=escape(title), course=escape(course), return_url=return_to[0], return_label=return_to[1],
        page_count=page_count, workbook_pdf=workbook.as_posix(), key_pdf=key.as_posix(),
        key_caption='Ключ к тетради · страница 1' if key_count == 1 else f'Ключ к тетради · {key_count} стр.',
        page_links='\n        '.join(page_links), pages='\n    '.join(previews),
        key_preview='\n      '.join(page_preview(image, output, f'Страница {i} ключа к тетради')
                                  for i, image in enumerate(keys, 1)),
    )
    (output / name).write_text(html, encoding='utf-8')


def publish_editions(output):
    catalog = ROOT / EDITIONS / 'CATALOG.csv'
    entries = ['<li><a href="workbook.html">My first day · 10 страниц и ключ</a></li>']
    if catalog.is_file():
        with catalog.open(encoding='utf-8-sig', newline='') as stream:
            editions = list(csv.DictReader(stream))
        for row in editions:
            workbook, key = (Path(row[kind]) for kind in ('workbook', 'key'))
            for kind, path in zip(('workbook', 'key'), (workbook, key)):
                if not (ROOT / path).resolve().is_relative_to(ROOT / EDITIONS):
                    raise ValueError(f'Edition path must be in the print library: {path}')
                if sha256((ROOT / path).read_bytes()).hexdigest() != row[f'{kind}_sha256']:
                    raise ValueError(f'Edition PDF checksum mismatch: {path}')
                target = output / path
                target.parent.mkdir(parents=True, exist_ok=True)
                copyfile(ROOT / path, target)
            name = f'{row["id"].lower()}.html'
            write_workbook(output, name, workbook, key, int(row['pages']), int(row['key_pages']),
                           row['title'], f'{row["course"]} · {row["lesson"]} · Пилот', ('workbooks.html', 'К тетрадям'))
            entries.append(f'<li><a href="{escape(name)}">{escape(row["title"])} · {row["pages"]} стр. и ключ</a></li>')
    library = '''<!doctype html>
<html lang="ru"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Тетради · LINGUA STUDIO</title><link rel="stylesheet" href="lesson.css"></head>
<body><header class="topbar"><div class="wrap bar"><a class="brand" href="./"><span aria-hidden="true">L</span> LINGUA STUDIO</a></div></header>
<main class="wrap"><div class="introduction"><h1>Тетради онлайн</h1></div>
<ul class="materials">{entries}</ul></main></body></html>
'''
    (output / 'workbooks.html').write_text(library.format(entries='\n'.join(entries)), encoding='utf-8')


def build(output):
    output.mkdir(parents=True, exist_ok=True)
    if any(output.iterdir()):
        raise ValueError(f'Choose an empty output directory: {output}')

    for path in ASSETS:
        target = output / path
        target.parent.mkdir(parents=True, exist_ok=True)
        copyfile(ROOT / path, target)
    for name in ('lesson.css', 'progress.js'):
        copyfile(LESSON / name, output / name)

    # The public lesson is mounted at the project site root. The local lesson stays in workspace/.
    script = (LESSON / 'lesson.js').read_text(encoding='utf-8')
    (output / 'lesson.js').write_text(script.replace('../../01_RELEASES/', '01_RELEASES/'), encoding='utf-8')
    html = (LESSON / 'index.html').read_text(encoding='utf-8')
    html = html.replace('../../01_RELEASES/', '01_RELEASES/').replace('../../START-ALL-LANGUAGES.html', './')
    html = html.replace('<a href="#materials">Материалы урока</a>', '<a href="workbook.html">Тетрадь</a>')
    html = html.replace('<ul class="materials">', '<ul class="materials">\n'
                        '            <li><a href="workbook.html">Тетрадь онлайн · страницы 1–10</a></li>\n'
                        '            <li><a href="workbooks.html">Все тетради онлайн</a></li>')
    (output / 'index.html').write_text(html, encoding='utf-8')

    write_workbook(output, 'workbook.html', WORKBOOK, KEY, 10, 1, 'Тетрадь к уроку',
                   'My first day', ('./', 'Вернуться к уроку'))
    publish_editions(output)
    print(f'Public lesson prepared in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.output.resolve())
