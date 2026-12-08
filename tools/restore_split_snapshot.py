"""Restore historical snapshot contents from split release, preserving existing outputs."""
from pathlib import Path
import argparse,json,zipfile,hashlib
from prepare_split_workspace import verify
from prepare_workspace import ROOT,BASE,safe_parts,hash_file
def main():
    p=argparse.ArgumentParser(); p.add_argument('version',choices=[f'1.{n}' for n in range(22)]); p.add_argument('output',type=Path); a=p.parse_args()
    hashes=verify(); s=next(x for x in json.loads((BASE/'snapshot-index.json').read_text(encoding='utf-8')) if x['version']==a.version)
    dest=a.output.resolve(); dest.parent.mkdir(parents=True,exist_ok=True)
    f=dest.open('xb')
    try:
        with f, zipfile.ZipFile(f,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
            for orig,canonical in s['paths']:
                safe_parts(orig); src=ROOT.joinpath(*safe_parts(canonical))
                if hash_file(src)!=hashes[canonical]: raise ValueError(canonical)
                z.write(src,orig)
        with zipfile.ZipFile(dest) as z:
            if z.namelist()!=[a for a,b in s['paths']]: raise ValueError('Paths differ')
            for orig,canonical in s['paths']:
                if hashlib.sha256(z.read(orig)).hexdigest()!=hashes[canonical]: raise ValueError(orig)
        print(f'PASS: restored {len(s["paths"])} files; ZIP bytes may differ.')
    except BaseException:
        dest.unlink(missing_ok=True); raise
if __name__=='__main__': main()
