"""Verify the offline portal's local links and the printable PDF catalog."""

import csv
import hashlib
import json
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit


ROOT = Path(__file__).resolve().parent.parent
PAGES = ('index.html', 'START-ALL-LANGUAGES.html', 'START-ALL-WORKBOOKS.html', 'RELEASES.html', 'STATUS.html', '00_FIRST_STEPS/START-FIRST-STEPS.html')


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.refs = []
        self.ids = set()
        self.feed(path.read_text(encoding='utf-8-sig'))

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        if 'id' in attributes:
            self.ids.add(attributes['id'])
        if tag in ('a', 'link', 'script', 'img'):
            self.refs.extend(attributes[name] for name in ('href', 'src') if attributes.get(name))


def verify(root):
    pages = {(root / name).resolve(): Page(root / name) for name in PAGES}
    link_count = 0
    for path, page in pages.items():
        for reference in page.refs:
            url = urlsplit(reference)
            if url.scheme or url.netloc:
                raise ValueError(f'External reference in offline navigation: {path.name} -> {reference}')
            target = (path.parent / unquote(url.path)).resolve() if url.path else path
            if not target.is_relative_to(root) or not target.is_file():
                raise ValueError(f'Broken link: {path.name} -> {reference}')
            if url.fragment and target in pages and unquote(url.fragment) not in pages[target].ids:
                raise ValueError(f'Broken anchor: {path.name} -> {reference}')
            link_count += 1

    state = json.loads((root / '02_EVIDENCE' / 'LOCAL-BUILD.json').read_text(encoding='utf-8'))
    catalog = root / 'PRINT_WORKBOOKS' / 'CATALOG.csv'
    with catalog.open(encoding='utf-8-sig', newline='') as stream:
        books = list(csv.DictReader(stream))
    if len(books) != state['workbooks']['unique'] or len(books) != len({row['sha256'] for row in books}):
        raise ValueError('The recorded PDF count differs from the catalog')
    if sum(int(row['pages']) for row in books) != state['workbooks']['pages']:
        raise ValueError('The recorded page count differs from the catalog')

    table = pages[root / 'START-ALL-WORKBOOKS.html']
    linked_books = {unquote(link) for link in table.refs if link.startswith('PRINT_WORKBOOKS/') and link.lower().endswith('.pdf')}
    listed_books = {row['pdf'] for row in books}
    edition_catalog = catalog.parent / 'EDITIONS' / 'CATALOG.csv'
    editions = []
    if edition_catalog.is_file():
        with edition_catalog.open(encoding='utf-8-sig', newline='') as stream:
            editions = list(csv.DictReader(stream))
        for row in editions:
            if row['source'] not in listed_books:
                raise ValueError(f'Edition source is missing in the original catalog: {row["source"]}')
            for kind in ('workbook', 'key'):
                path = (root / row[kind]).resolve()
                if not path.is_relative_to(edition_catalog.parent) or hashlib.sha256(path.read_bytes()).hexdigest() != row[f'{kind}_sha256']:
                    raise ValueError(f'Edition PDF checksum mismatch: {row[kind]}')
        listed_books.update(row[kind] for row in editions for kind in ('workbook', 'key'))
    if linked_books != listed_books:
        raise ValueError('The print library links and catalog PDF entries differ')
    for row in books:
        for key in ('pdf', 'source'):
            path = (root / row[key]).resolve()
            if not path.is_relative_to(root) or hashlib.sha256(path.read_bytes()).hexdigest() != row['sha256']:
                raise ValueError(f'PDF checksum mismatch: {row[key]}')
    details = f' Verified the edition catalog for {len(editions)} workbook and key pairs.' if editions else ''
    print(f'PASS: {len(pages)} pages, {link_count} local links, {len(books)} PDF copies match their originals.{details}')


if __name__ == '__main__':
    try:
        verify(ROOT)
    except (ValueError, OSError) as error:
        raise SystemExit(f'ERROR: {error}') from error
