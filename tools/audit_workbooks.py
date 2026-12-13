"""Verify the archived workbook inventory with PyMuPDF and write a page-level summary per PDF."""

import argparse
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path

import pymupdf


ROOT = Path(__file__).resolve().parents[1]
FIELDS = ('group', 'edition', 'pdf', 'sha256', 'bytes', 'pages', 'a4_pages', 'pages_with_text')


def inspect(book):
    path = ROOT / book['pdf']
    original = ROOT / book['source']
    contents = path.read_bytes()
    if sha256(contents).hexdigest() != book['sha256'] or contents != original.read_bytes():
        raise ValueError(f'PDF differs from its recorded original: {book["pdf"]}')
    with pymupdf.open(stream=contents, filetype='pdf') as document:
        if document.needs_pass or document.page_count != int(book['pages']):
            raise ValueError(f'Incorrect page count or password required: {book["pdf"]}')
        a4_pages = 0
        pages_with_text = 0
        for page in document:
            width, height = sorted((page.rect.width, page.rect.height))
            a4_pages += abs(width - 595.28) <= 2 and abs(height - 841.89) <= 2
            pages_with_text += any(char.isalnum() for char in page.get_text())
        return {
            'group': book['group'], 'edition': book['edition'], 'pdf': book['pdf'], 'sha256': book['sha256'],
            'bytes': len(contents), 'pages': document.page_count, 'a4_pages': a4_pages,
            'pages_with_text': pages_with_text,
        }


def audit(output):
    with (ROOT / 'PRINT_WORKBOOKS' / 'CATALOG.csv').open(encoding='utf-8-sig', newline='') as source:
        inventory = [inspect(book) for book in csv.DictReader(source)]
    with output.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.DictWriter(stream, FIELDS, lineterminator='\n')
        writer.writeheader()
        writer.writerows(inventory)
    groups = defaultdict(list)
    for book in inventory:
        groups[book['group']].append(book)
    groups['TOTAL'] = inventory
    for group, books in groups.items():
        numbers = ' '.join(f'{name}={sum(book[name] for book in books)}' for name in FIELDS[4:])
        print(f'{group}: pdfs={len(books)} {numbers}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    audit(args.output)
