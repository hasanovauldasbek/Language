from pathlib import Path
import hashlib, sys
root=Path(__file__).resolve().parent.parent
errors=[]; n=0
for line in (root/'03_MANAGEMENT/SHA256SUMS.txt').read_text(encoding='utf-8').splitlines():
    digest, name=line.split('  ',1); f=root/name; n+=1
    if not f.is_file() or hashlib.sha256(f.read_bytes()).hexdigest()!=digest: errors.append(name)
print(f'Checked {n} files; mismatches: {len(errors)}')
for e in errors: print(e)
sys.exit(bool(errors))
