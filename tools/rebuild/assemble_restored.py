"""Build LINGUA STUDIO from the verified transfer, including a missing-core recovery.

Requires Python 3.10+. The build always uses a new output directory.
"""

import argparse
import csv
import hashlib
import io
import json
import re
import runpy
import shutil
import stat
import subprocess
import sys
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path


CORE = '00-CODEX-CORE.zip'
ASSEMBLY = '00-ASSEMBLY-START.zip'
RECOVERY = '16_RECOVERY_DOCUMENTATION'
KIT = Path(__file__).resolve().parent
EARLY_FOLDERS = ('01_LINGUA_1', '02_LINGUA_2', '03_HANDWRITING_3', '04_WRITING_LAB_4')


def sha256(path):
    digest = hashlib.sha256()
    with path.open('rb') as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def load_json(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))


def csv_rows(path):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def project_path(root, name):
    parts = name.split('/')
    if '\\' in name or any(
        not part or part in {'.', '..'} or part.endswith((' ', '.'))
        or re.search(r'[\x00-\x1f:<>"|?*]', part)
        or re.fullmatch(r'(?i:CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])', part.split('.')[0])
        for part in parts
    ):
        raise ValueError(f'Invalid project path: {name!r}')
    return root.joinpath(*parts)


def verify_parts(source):
    with zipfile.ZipFile(source / ASSEMBLY) as archive:
        manifest = json.loads(archive.read('ALL-MANIFEST.json'))
    present = []
    absent = []
    for entry in manifest['base_archives'] + manifest['supplement_archives']:
        path = project_path(source, entry['name'])
        if not path.is_file():
            absent.append(path.name)
        elif path.stat().st_size == entry['bytes'] and sha256(path) == entry['sha256']:
            present.append(path)
        else:
            raise ValueError(f'Size or SHA-256 mismatch: {path.name}')
    if set(absent) - {CORE}:
        raise ValueError('Required input archives missing: ' + ', '.join(absent))
    print(f'PASS: {len(present)} transfer ZIPs match SHA-256. Missing: {", ".join(absent) or "none"}.', flush=True)
    return present, absent


def extract_parts(root, paths):
    casing = {}
    for path in paths:
        with zipfile.ZipFile(path) as archive:
            for entry in archive.infolist():
                if entry.is_dir():
                    continue
                name = entry.filename
                target = project_path(root, name)
                if stat.S_ISLNK(entry.external_attr >> 16):
                    raise ValueError(f'Unexpected symbolic link: {name}')
                previous = casing.setdefault(name.casefold(), name)
                if previous != name:
                    raise ValueError(f'Case collision: {previous}, {name}')
                data = archive.read(entry)
                if target.exists():
                    if target.read_bytes() != data:
                        raise ValueError(f'Conflicting transfer entry: {name}')
                else:
                    target.parent.mkdir(parents=True, exist_ok=True)
                    with target.open('xb') as stream:
                        stream.write(data)


def include_master_archives(root, supplied):
    audit = load_json(root / RECOVERY / 'ORIGINAL-ARCHIVE-AUDIT.json')
    originals = {entry['archive']: entry for entry in audit['master_archives']}
    included = []
    for source in supplied:
        details = originals.get(source.name)
        if not details or source.stat().st_size != details['original_bytes'] or sha256(source) != details['original_sha256']:
            raise ValueError(f'Optional MASTER archive differs from the historical audit: {source.name}')
        target = root / 'baseline' / 'originals' / source.name
        target.parent.mkdir(parents=True, exist_ok=True)
        if not target.exists():
            shutil.copyfile(source, target)
            included.append(source.name)
    return included


def recover_missing(root, expected, inventory):
    """Recover original paths from byte-identical copies in the transfer or nested ZIPs."""
    matches = defaultdict(list)
    for name, digest in expected.items():
        if not project_path(root, name).is_file():
            matches[digest].append(name)
    sizes = {int(row['bytes']) for row in inventory if row['sha256'] in matches}
    provenance = {}
    seen = set()

    def restore(data, digest, source):
        for name in matches.pop(digest, ()):
            target = project_path(root, name)
            target.parent.mkdir(parents=True, exist_ok=True)
            with target.open('xb') as stream:
                stream.write(data)
            provenance[name] = source

    def scan_archive(source, label, depth):
        with zipfile.ZipFile(source) as archive:
            for entry in archive.infolist():
                nested = depth > 0 and entry.filename.lower().endswith('.zip')
                if entry.is_dir() or (entry.file_size not in sizes and not nested):
                    continue
                data = archive.read(entry)
                digest = hashlib.sha256(data).hexdigest()
                location = f'{label} > {entry.filename}'
                restore(data, digest, location)
                if nested and digest not in seen:
                    seen.add(digest)
                    scan_archive(io.BytesIO(data), location, depth - 1)

    files = sorted(path for path in root.rglob('*') if path.is_file())
    for path in files:
        if path.stat().st_size in sizes:
            digest = sha256(path)
            if digest in matches:
                restore(path.read_bytes(), digest, path.relative_to(root).as_posix())
    for path in files:
        if matches and path.suffix.lower() == '.zip':
            digest = sha256(path)
            if digest not in seen:
                seen.add(digest)
                scan_archive(path, path.relative_to(root).as_posix(), depth=3)
    return provenance


def recover_snapshot_metadata(root, master):
    recovered = {}
    index = 'baseline/snapshot-index.json'

    def restore(name, data, source):
        digest = master.get(name)
        if digest and hashlib.sha256(data).hexdigest() == digest:
            target = project_path(root, name)
            with target.open('xb') as stream:
                stream.write(data)
            recovered[name] = source
            return True
        return False

    for snapshot in load_json(root / index):
        version = snapshot['version']
        checksum = f'03_MANAGEMENT/SHA256SUMS-{version}.txt'
        if checksum in master and not (root / checksum).is_file():
            paths = [pair for pair in snapshot['paths'] if pair[0] != checksum]
            for order in (paths, sorted(paths)):
                contents = ''.join(f'{master[canonical]}  {original}\n' for original, canonical in order)
                if restore(checksum, contents.encode('utf-8'), f'{index} + baseline/verified-hashes.json'):
                    break
        readme = f'READ-ME-FIRST-{version}.txt'
        if readme in master and not (root / readme).is_file():
            contents = f'Open START-{version}.html. Previous releases unchanged.\n'
            restore(readme, contents.encode('utf-8'), 'READ-ME-FIRST template verified against baseline/verified-hashes.json')
    return recovered


def check_files(root, expectations):
    missing = {}
    for name, digest in sorted(expectations.items()):
        path = project_path(root, name)
        if not path.is_file():
            missing[name] = digest
        elif sha256(path) != digest:
            raise ValueError(f'Original file SHA-256 mismatch: {name}')
    return missing


def prepare_workspace(root, master, missing):
    reference = runpy.run_path(str(root / 'tools' / 'prepare_workspace.py'))
    workspace = root / 'workspace'
    workspace.mkdir()
    copied = 0
    for prefix, folder in reference['MAP'].items():
        for original, digest in master.items():
            if not original.startswith(prefix) or original in missing:
                continue
            relative = f'{folder}/{original.removeprefix(prefix)}'
            target = project_path(workspace, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            with project_path(root, original).open('rb') as source, target.open('xb') as dest:
                shutil.copyfileobj(source, dest)
            if sha256(target) != digest:
                raise ValueError(f'Workspace copy changed: {relative}')
            copied += 1
    english = 'ENGLISH-2.4-Grammar-complete.zip'
    people = 'ENGLISH-2.3-People-complete.zip'
    shutil.copyfile(root / 'baseline' / english, workspace / english)
    with zipfile.ZipFile(workspace / english) as archive, archive.open(people) as source, (workspace / people).open('xb') as dest:
        shutil.copyfileobj(source, dest)
    (workspace / 'reports').mkdir()
    (workspace / 'WORKSPACE.md').write_text(
        f'# Редактируемая копия\n\n{copied} исходных файлов MASTER 1.21 сверены по SHA-256. '
        'Точки входа и порядок продолжения описаны в [START-CODEX.md](../START-CODEX.md).\n', encoding='utf-8',
    )
    return copied


def restore_originals(root):
    original = runpy.run_path(str(root / 'tools' / 'restore_original_folders.py'))
    index = load_json(root / 'supplement' / 'original-folders-index.json')
    dest = root / 'recovered_originals'
    loose_missing = {}
    for name, ref in sorted(index['folders'].items()):
        if 'path' in ref and not project_path(root, ref['path']).is_file():
            loose_missing[f'recovered_originals/folders/{name}'] = ref['sha256']
            continue
        original['write_new'](project_path(dest / 'folders', name), original['data'](ref))

    standalone = dest / 'standalone-zips'
    standalone.mkdir(parents=True, exist_ok=True)
    exact = entries = 0
    for name, spec in sorted(index['standalone_releases'].items()):
        target = project_path(standalone, name)
        expected = spec['entries']
        if 'exact_source' in spec:
            original['write_new'](target, original['data'](spec['exact_source']))
            if sha256(target) != spec['original_sha256'] or target.stat().st_size != spec['original_bytes']:
                raise ValueError(f'Original ZIP differs: {name}')
            exact += 1
        else:
            with zipfile.ZipFile(target, 'x') as archive:
                for member, ref in expected.items():
                    project_path(root, member)
                    archive.writestr(zipfile.ZipInfo(member), original['data'](ref), zipfile.ZIP_DEFLATED, 3)
        original['validate_zip'](target, expected)
        entries += len(expected)
    return {
        'loose': len(index['folders']) - len(loose_missing), 'missing': loose_missing,
        'standalone': len(index['standalone_releases']), 'exact_zips': exact, 'entries': entries,
    }


def verify_attachments(root):
    records = load_json(root / '15_RECOVERED_REVISIONS' / 'ATTACHMENTS-RECOVERED.json')
    absent = check_files(root, {row['path']: row['sha256'] for row in records})
    if absent:
        raise ValueError(f'Missing recovered attachments: {list(absent)}')
    return len(records)


def write_evidence(root, state, provenance):
    evidence = root / '02_EVIDENCE'
    evidence.mkdir(exist_ok=True)
    (evidence / 'LOCAL-BUILD.json').write_text(json.dumps(state, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    with (evidence / 'MISSING-ORIGINALS.tsv').open('w', encoding='utf-8-sig', newline='') as stream:
        rows = csv.writer(stream, delimiter='\t')
        rows.writerow(('section', 'path', 'expected_sha256'))
        for section in ('master', 'handoff', 'originals'):
            rows.writerows((section, name, digest) for name, digest in state[section]['missing'].items())
    with (evidence / 'RECOVERED-PATHS.tsv').open('w', encoding='utf-8-sig', newline='') as stream:
        rows = csv.writer(stream, delimiter='\t')
        rows.writerow(('path', 'matched_source'))
        rows.writerows(sorted(provenance.items()))


def assemble(root, transfer, supplied, absent, original_masters):
    from build_portal import build_portal, collect_workbooks

    extract_parts(root, [transfer, *supplied])
    included = include_master_archives(root, original_masters)
    subprocess.run([sys.executable, '-B', '-X', 'utf8', str(root / 'RESTORE-ENGLISH-24.py')], cwd=root, check=True)
    master = load_json(root / 'baseline' / 'verified-hashes.json')
    inventory = csv_rows(root / RECOVERY / 'FILE-INVENTORY.csv')
    handoff = {
        row['relative_path']: row['sha256'] for row in inventory
        if row['relative_path'] not in master and row['relative_path'].startswith(
            ('docs/', 'evidence/', 'tools/restore_snapshot.py', '.gitignore', 'AGENTS.md', 'STATUS.md', 'PLANS.md',
             'START-CODEX.md', 'START-ALL-LANGUAGES.html', 'README-CODEX.md', 'START-GRAMMAR.bat', 'PREPARE-')
        )
    }
    provenance = recover_missing(root, {**master, **handoff}, inventory)
    provenance.update(recover_snapshot_metadata(root, master))
    missing = check_files(root, master)
    handoff_missing = check_files(root, handoff)
    print(f'PASS: {len(master) - len(missing)} / {len(master)} MASTER originals match. Missing: {len(missing)}.', flush=True)
    state = {
        'input': {'verified': len(supplied), 'missing': absent, 'original_masters': included},
        'master': {'expected': len(master), 'verified': len(master) - len(missing), 'missing': missing},
        'handoff': {'missing': handoff_missing},
        'workspace': prepare_workspace(root, master, missing),
        'originals': restore_originals(root),
        'attachments': verify_attachments(root),
        'snapshots': len(load_json(root / 'baseline' / 'snapshot-index.json')),
    }
    for name in EARLY_FOLDERS:
        shutil.copytree(root / '00_FIRST_STEPS' / name, root / name)
    books = collect_workbooks(root, csv_rows(root / RECOVERY / 'WORKBOOK-CATALOG.csv'))
    state['workbooks'] = {'unique': len(books), 'pages': sum(row['pages'] for row in books)}
    write_evidence(root, state, provenance)
    build_portal(root, state, books)
    subprocess.run([sys.executable, '-B', '-X', 'utf8', str(root / 'tools' / 'check_site.py')], cwd=root, check=True)
    print(f'PASS: {state["workspace"]} editable sources, {state["originals"]["standalone"]} standalone releases, {len(books)} PDFs.', flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, default=Path.cwd(), help='Directory containing 00-ASSEMBLY-START.zip and the original transfer parts.')
    parser.add_argument('--output', type=Path, default=Path('LINGUA STUDIO RESTORED'))
    parser.add_argument('--master-archive', type=Path, action='append', default=[], help='Optional original MASTER ZIP listed in the historical audit. May be repeated.')
    parser.add_argument('--verify-only', action='store_true', help='Check sizes and SHA-256 of the transfer parts without extracting.')
    args = parser.parse_args()
    try:
        present, absent = verify_parts(args.source.resolve())
        if args.verify_only:
            return
        output = args.output.resolve()
        if output.exists():
            raise FileExistsError(f'Output already exists: {output}')
        output.parent.mkdir(parents=True, exist_ok=True)
        with tempfile.TemporaryDirectory(prefix='.lingua-stage-', dir=output.parent) as tmp:
            root = Path(tmp) / 'project'
            assemble(root, args.source.resolve() / ASSEMBLY, present, absent, args.master_archive)
            if output.exists():
                raise FileExistsError(f'Output already exists: {output}')
            root.rename(output)
        print(f'PASS: {output}')
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        parser.exit(1, f'ERROR: {error}\n')


if __name__ == '__main__':
    main()
