"""Verify exact baseline and deploy an editable workspace without overwriting it.
Python 3.10+; standard library only. Does not run historical build scripts.
"""
from pathlib import Path, PurePosixPath
import argparse, hashlib, io, json, os, shutil, stat, tempfile, zipfile

ROOT = Path(__file__).resolve().parent.parent
BASE = ROOT / 'baseline'
MASTER = BASE / 'LINGUA-STUDIO-MASTER-1.21.zip'
ENGLISH = BASE / 'ENGLISH-2.4-Grammar-complete.zip'
MAP = {
    '01_RELEASES/GRAND-GRAMMAR-2.4.10/': 'grammar',
    '01_RELEASES/ENGLISH-GRAMMAR-2.4/': 'english24',
    '01_RELEASES/ENGLISH-CURRICULUM-2.0/': 'curriculum',
    '01_RELEASES/LINGUA-05-RU/release/': 'russian',
    '01_RELEASES/LINGUA-06-UZ/release/': 'uzbek',
    '01_RELEASES/DAVLAT-03/release/': 'davlat',
}

def digest(stream):
    h = hashlib.sha256()
    for chunk in iter(lambda: stream.read(1024 * 1024), b''):
        h.update(chunk)
    return h.hexdigest()

def hash_file(p):
    with p.open('rb') as f:
        return digest(f)

def load_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def safe_parts(name):
    p = PurePosixPath(name)
    if not name or name.startswith('/') or '\\' in name or ':' in name or not p.parts or '..' in p.parts or '.' in p.parts:
        raise ValueError(f'Unsafe archive path: {name!r}')
    return p.parts

def verify():
    archives = load_json(BASE / 'archive-manifest.json')
    for file in (MASTER, ENGLISH):
        expected = archives[file.name]
        if file.stat().st_size != expected['bytes'] or hash_file(file) != expected['sha256']:
            raise ValueError(f'Archive changed: {file.name}')
    hashes = load_json(BASE / 'verified-hashes.json')
    with zipfile.ZipFile(MASTER) as z:
        names = z.namelist()
        if len(names) != len(set(names)) or set(names) != set(hashes):
            raise ValueError('Archive index differs')
        for i in z.infolist():
            safe_parts(i.filename)
            if i.is_dir() or stat.S_ISLNK(i.external_attr >> 16):
                raise ValueError(f'Unexpected non-regular entry: {i.filename}')
            with z.open(i) as f:
                if digest(f) != hashes[i.filename]:
                    raise ValueError(f'File changed: {i.filename}')
    print(f'PASS: 2 exact ZIPs, {len(hashes)} master files SHA-256 verified.', flush=True)
    return hashes

def extract_member(z, name, path, expected):
    path.parent.mkdir(parents=True, exist_ok=True)
    with z.open(name) as src, path.open('xb') as dst:
        shutil.copyfileobj(src, dst)
    if hash_file(path) != expected:
        raise ValueError(f'Extracted hash differs: {name}')

def deploy(target, hashes, history=False):
    if target.exists():
        print(f'Preserved existing {target}. No files overwritten.', flush=True)
        return False
    tmp = Path(tempfile.mkdtemp(prefix='.lingua-stage-', dir=target.parent))
    try:
        used = set()
        with zipfile.ZipFile(MASTER) as z:
            for name, expected in hashes.items():
                if history:
                    rel = name
                else:
                    match = next(((p, d) for p, d in MAP.items() if name.startswith(p)), None)
                    if match is None:
                        continue
                    p, d = match
                    rel = d + '/' + name[len(p):]
                key = rel.casefold()
                if key in used:
                    raise ValueError(f'Case-insensitive collision: {rel}')
                used.add(key)
                extract_member(z, name, tmp.joinpath(*safe_parts(rel)), expected)
        if not history:
            shutil.copy2(ENGLISH, tmp / ENGLISH.name)
            with zipfile.ZipFile(ENGLISH) as z:
                name = 'ENGLISH-2.3-People-complete.zip'
                with z.open(name) as src, (tmp/name).open('xb') as dst:
                    shutil.copyfileobj(src, dst)
                with zipfile.ZipFile(tmp/name) as nested:
                    if nested.testzip():
                        raise ValueError('Nested English 2.3 CRC failure')
            (tmp/'reports').mkdir()
            (tmp/'WORKSPACE.md').write_text('Editable copy of MASTER 1.21. Do not run old packaging scripts without audit. See ../AGENTS.md and ../STATUS.md.\n', encoding='utf-8')
        # No destructive replace: fail if another process created target meanwhile.
        if target.exists():
            raise FileExistsError(target)
        tmp.rename(target)
        print(f'PASS: extracted {len(used)} verified source files to {target}', flush=True)
        return True
    finally:
        if tmp.exists():
            shutil.rmtree(tmp)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    group = p.add_mutually_exclusive_group()
    group.add_argument('--verify-only', action='store_true')
    group.add_argument('--history', action='store_true', help='Extract all historical files into baseline/unpacked (never overwrite).')
    args = p.parse_args()
    hashes = verify()
    if not args.verify_only:
        deploy(BASE/'unpacked' if args.history else ROOT/'workspace', hashes, args.history)
    print('Next: read AGENTS.md, STATUS.md and START-CODEX.md.', flush=True)

if __name__ == '__main__':
    main()
