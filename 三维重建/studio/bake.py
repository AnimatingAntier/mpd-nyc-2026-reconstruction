"""Render independent stages and pack the useful monochrome scene passes.
Use python bake.py 01 02 ... --blender "blender".
Runs Blender as a background process. Native scene files remain editable and untouched.
"""
from pathlib import Path
from film import condense,readraw,ROOT,P,frame,save,np
import argparse,tempfile,os,sys,shutil,time,subprocess as sp,json,re
def one(stage,args):
    dest=args.dest/stage;dest.mkdir(parents=True,exist_ok=True)
    scene=ROOT/'scenes'/(stage+'.blend')
    if not scene.exists():raise FileNotFoundError(scene)
    path=Path(args.work);path.mkdir(parents=True,exist_ok=True)
    now=time.perf_counter()
    with tempfile.TemporaryDirectory(prefix='render_'+stage+'_',dir=path) as temp:
        tmp=Path(temp)
        command=[str(args.blender),'-b','--factory-startup','-noaudio',str(scene),'-t','9','--python-exit-code','1','-P',str(P/'render.py'),'--',temp,'100',str(args.samples)]
        if args.frames:command+=args.frames.split(',')
        if args.meta:command+=['--meta']
        n=0
        p=sp.Popen(command,stdout=sp.PIPE,stderr=sp.STDOUT,encoding='utf-8',errors='replace')
        try:
            for line in p.stdout:
                if not line.startswith('FRAME '):
                    if not any(x in line for x in ['| Saved:', 'HIPEW initialization failed']):print(line.strip(),flush=True)
                    continue
                i=int(line.split()[1]);base=f'F{i:04d}'
                src=tmp/(base+'.exr');target=dest/(base+'.exr')
                settings=src.with_suffix('.json')
                if not args.meta:
                    check=dest/(base+'_working.exr')
                    condense(src,check)
                    if n==0:
                        y,a,z=readraw(check)
                        assert y.shape==(1734,3840) and np.isfinite(y).all()
                        del y,a,z
                    check.replace(target);src.unlink()
                shutil.copyfile(settings,target.with_suffix('.json'))
                n+=1
                if n==1 or n%12==0:
                    avg=(time.perf_counter()-now)/n
                    print(stage,line.strip(),f'packed mean {avg:.2f}s',flush=True)
                if not args.meta and (n==1 or n%16==0):save(args.proofs/stage/(base+'.jpg'),frame(target,960))
            if p.wait() or not n:raise RuntimeError('Blender batch failed: '+stage)
            print('COMPLETE',stage,n,'frames',round(time.perf_counter()-now,1),'seconds',flush=True)
        finally:
            if p.poll() is None:p.terminate();p.wait()
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stages',nargs='+')
    parser.add_argument('--blender',default=os.getenv('NYC_BLENDER','blender'),type=Path)
    parser.add_argument('--dest',default=ROOT/'renders',type=Path)
    parser.add_argument('--proofs',default=ROOT/'review',type=Path)
    parser.add_argument('--work',default=ROOT/'renders'/'scratch',type=Path)
    parser.add_argument('--frames',help='only a source range, e.g. 0:5,23,34')
    parser.add_argument('--samples',type=int,default=0,help='0 uses the saved Cycles sample setting')
    parser.add_argument('--meta',action='store_true',help='update only projections, grading and effect controls')
    a=parser.parse_args()
    for stage in a.stages:one(stage,a)
if __name__=='__main__':main()
