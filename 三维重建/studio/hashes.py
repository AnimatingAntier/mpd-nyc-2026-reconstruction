"""Verify the shipped files after a move. Nothing is modified in check mode."""
import argparse,os,sys,hashlib,json,time
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from runenv import ART
ROOT=ART.parent
OUT=ART/'manifest'/'files.sha256'
def filehash(path):
    with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def initial():
    ignore=[ART/'delivery',ART/'history',ART/'comps/history',ART/'runtime/venv',ART/'renders/scratch']
    for p in sorted(ROOT.rglob('*')):
        if any(t.startswith('.') for t in p.relative_to(ROOT).parts):continue
        if not p.is_file() or p==OUT or '__pycache__' in p.parts or p.name.startswith('.') or p.name.lower()=='thumbs.db':continue
        if any(p.is_relative_to(k) for k in ignore):continue
        if p.suffix in ('.pyc','.tmp','.blend1','.blend2','.writing','.log'):continue
        if not p.resolve().is_relative_to(ROOT):raise ValueError('Not a project file '+str(p))
        yield p
def read_index():
    if not OUT.exists():raise FileNotFoundError(OUT)
    result={}
    for line in OUT.read_text(encoding='utf8').splitlines():
        h,name=line.split('  ',1);p=(ROOT/name).resolve()
        if not p.is_relative_to(ROOT) or len(h)!=64 or not all(c in '0123456789abcdef' for c in h):raise ValueError(name)
        if p in result:raise ValueError('Duplicate record '+name)
        result[p]=h
    return result
def verify(write=False):
    index={} if write else read_index()
    paths=list(initial()) if write else list(index)
    if not paths:raise RuntimeError('No files to check')
    if write and OUT.exists():raise FileExistsError('Original index already exists')
    def work(p):
        try:return p,filehash(p),p.stat().st_size
        except OSError as error:
            if write:raise
            return p,'',0
    bad=[];bytes0=0;start=time.monotonic()
    with ThreadPoolExecutor(max_workers=2) as pool:
        for j,(p,h,size) in enumerate(pool.map(work,paths),1):
            if write:index[p]=h
            elif index[p]!=h:
                bad.append(p)
                if len(bad)<=25:print('CHANGED' if h else 'MISSING',p.relative_to(ROOT))
            bytes0+=size
            if j%500==0:print('Checked',j,'/',len(paths),'%.1f GiB'%(bytes0/2**30),flush=True)
    if write:
        out=''.join(h+'  '+p.relative_to(ROOT).as_posix()+'\n' for p,h in index.items())
        with OUT.open('x',encoding='utf8',newline='\n') as f:f.write(out)
    print('INDEXED' if write else 'COMPARED',len(index),'files',bytes0,'bytes',len(bad),'changed or missing, %.1f s'%(time.monotonic()-start))
    if bad:print('Local edits also count as changes. The check did not modify anything.');return False
    return True
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--create',action='store_true',help='One-time creation of the original delivery manifest')
    if not verify(ap.parse_args().create):sys.exit(1)
