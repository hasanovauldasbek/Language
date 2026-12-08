"""Verify extracted MASTER content, then create editable workspace, never overwrite."""
from pathlib import Path
import shutil, tempfile, json, zipfile, argparse
from prepare_workspace import ROOT, BASE, MAP, hash_file, safe_parts

def verify():
    hashes=json.loads((BASE/'verified-hashes.json').read_text(encoding='utf-8'))
    bad=[]
    for name,h in hashes.items():
        p=ROOT.joinpath(*safe_parts(name))
        if not p.is_file(): bad.append('MISSING '+name)
        elif hash_file(p)!=h: bad.append('CHANGED '+name)
    if bad:
        print('\n'.join(bad[:40])); raise SystemExit(f'FAIL: {len(bad)} missing/changed files. Extract every part 00–12 into the same folder.')
    print(f'PASS: {len(hashes)} original files verified by SHA-256.')
    return hashes

def main():
    a=argparse.ArgumentParser(); a.add_argument('--verify-only',action='store_true'); args=a.parse_args()
    hashes=verify()
    if args.verify_only: return
    target=ROOT/'workspace'
    if target.exists(): print('Existing workspace preserved.'); return
    tmp=Path(tempfile.mkdtemp(prefix='.lingua-work-',dir=ROOT))
    try:
        used=set()
        for name,h in hashes.items():
            for prefix,d in MAP.items():
                if name.startswith(prefix):
                    rel=d+'/'+name[len(prefix):]; dst=tmp.joinpath(*safe_parts(rel))
                    if rel.casefold() in used: raise ValueError('Path collision: '+rel)
                    used.add(rel.casefold()); dst.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(ROOT.joinpath(*safe_parts(name)),dst)
                    if hash_file(dst)!=h: raise ValueError('Copy hash mismatch: '+rel)
                    break
        p=BASE/'ENGLISH-2.4-Grammar-complete.zip'
        if p.is_file():
            info=json.loads((BASE/'archive-manifest.json').read_text(encoding='utf-8'))[p.name]
            if p.stat().st_size!=info['bytes'] or hash_file(p)!=info['sha256']: raise ValueError('English input archive does not match original')
            shutil.copy2(p,tmp/p.name)
            with zipfile.ZipFile(p) as z, (tmp/'ENGLISH-2.3-People-complete.zip').open('xb') as f:
                with z.open('ENGLISH-2.3-People-complete.zip') as src: shutil.copyfileobj(src,f)
        else: print('Optional original English build-input ZIP absent; HTML runtime available, historical packaging scripts may require it.')
        (tmp/'reports').mkdir(); (tmp/'WORKSPACE.md').write_text('Editable workspace from verified MASTER 1.21. See ../README-SPLIT.md and ../AGENTS.md.',encoding='utf-8')
        if target.exists(): raise FileExistsError(target)
        tmp.rename(target); print(f'PASS: {len(used)} verified source files copied. Read START-CODEX.md.')
    finally:
        if tmp.exists(): shutil.rmtree(tmp)
if __name__=='__main__': main()
