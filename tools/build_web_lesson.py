"""Stage the public My first day lesson and previews of its original workbook."""

import argparse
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
                        '            <li><a href="workbook.html">Тетрадь онлайн · страницы 1–10</a></li>')
    (output / 'index.html').write_text(html, encoding='utf-8')

    page_dir = output / 'workbook-pages'
    page_dir.mkdir()
    pages = render_pages(output / WORKBOOK, 10, page_dir / 'workbook')
    key, = render_pages(output / KEY, 1, page_dir / 'key')
    page_links = []
    previews = []
    for number, image in enumerate(pages, 1):
        label = f'Страница {number}'
        page_links.append(f'<a href="#page-{number}" aria-label="{label}">{number}</a>')
        preview = page_preview(image, output, label, lazy=number > 1)
        previews.append(f'<figure id="page-{number}"><figcaption>{label}</figcaption>{preview}</figure>')
    template = Template((LESSON / 'workbook.template.html').read_text(encoding='utf-8'))
    workbook = template.substitute(
        workbook_pdf=WORKBOOK.as_posix(), key_pdf=KEY.as_posix(),
        page_links='\n        '.join(page_links), pages='\n    '.join(previews),
        key_preview=page_preview(key, output, 'Страница 1 ключа к тетради'),
    )
    (output / 'workbook.html').write_text(workbook, encoding='utf-8')
    print(f'Public lesson prepared in {output}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    build(args.output.resolve())
