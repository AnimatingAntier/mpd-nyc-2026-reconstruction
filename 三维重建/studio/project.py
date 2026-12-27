"""Local production console, 24p / 3840×2160. Commands do not play audio."""
from runenv import *
import subprocess as sp,json,datetime,time,tempfile,argparse
from timeline import CUT,ORDER,FRAMES,LEAD,ACTIVE,WIDTH,HEIGHT,RF,DELIVER,test_audio,still,cue
import registry
ALL=list(CUT);MODELS=ALL[:49]
def execute(cmd):
    print('>',sp.list2cmdline([str(a) for a in cmd]),flush=True)
    sp.run([str(a) for a in cmd],check=True)
def script(n,*args):
    execute([python(),'-B','-X','utf8',STUDIO/(n+'.py'),*args])
def blend(scene,script0,*args):
    cmd=[BL,'-b','--factory-startup','-noaudio']
    if scene:cmd.append(scene)
    execute(cmd+['--python-exit-code','1','-P',script0,'--',*args])
def archive(path):
    if not path.exists():return
    out=ART/'history'/datetime.datetime.now().strftime('%Y%m%d-%H%M%S-%f')/path.relative_to(ART)
    out.parent.mkdir(exist_ok=True,parents=True)
    shutil.copy2(path,out)
    print('BACKUP',out)
def locate(n,frame):
    lo,hi,_=CUT[n]
    k=lo+frame-1
    if k<lo or k>hi:raise ValueError('Local frame outside 1..'+str(hi-lo+1))
    return k
def smoke(n):
    params={'07':('station',.030,19),'08':('station',.030,19),'09':('station',.030,19),
            '21':('taxi',.039,19),'41':('portrait',.025,17),'42':('corner',.028,19),'45':('liberty',.035,17)}
    if n in ('39','40'):script('plumes','--steps',3,'--pressure',19)
    elif n in params:
        c,h,p=params[n]
        script('fluid','--chapter',c,'--cell',h,'--steps',3,'--pressure',p)
    else:print('This scene does not use a fluid solver.')
def source_check():
    print('Python',sys.version.split()[0])
    for tool in (BL,FF):
        print(tool,'OK' if Path(tool).is_file() or shutil.which(tool) else 'not on PATH (optional for stills)')
    paths=[scene_file(n) for n in MODELS]+[ART/'opening/02_Letterpress.blend']
    paths.extend(ART/'manifest'/(n+'.json') for n in MODELS)
    paths.extend(ART/'comps/motion'/(n+'.json.gz') for n in MODELS[1:])
    for n,f in [('03',126),('28',947),('37',1212),('45',1541)]:
        paths.extend(ART/'renders'/n/f'F{f:04d}.{ext}' for ext in ('json','exr'))
    paths.append(ART/'renders/steam/S1541.npz')
    for p in paths:
        if not p.is_file() or not p.stat().st_size:raise FileNotFoundError(p)
    count=0
    for n in MODELS[1:]:
        start,end,_=CUT[n]
        data=cue.archived(n)
        for k in range(start,end+1):
            if data[f'F{k-LEAD:04d}']['frame']!=k-LEAD:raise ValueError((n,k))
            count+=1
    print('Source check OK. 50 Blender scenes,',count,'animated frames, 4 composition examples.')
def doctor():
    import PIL,cv2,numpy,scipy,moderngl,resvg_py,OpenEXR,fontTools,tkinter
    from atmosphere import context
    print('Python',sys.version.split()[0],sys.executable)
    print('Blender',BL,'\nFFmpeg',FF)
    for path in (BL,FF):
        if not Path(path).is_file() and not shutil.which(str(path)):raise FileNotFoundError(path)
    test_audio()
    gl=context()
    if gl is None:raise RuntimeError('OpenGL 4.3 or higher required')
    print('OpenGL',gl.version_code,gl.info.get('GL_RENDERER',''))
    need=[ART/'opening/02_Letterpress.blend',ART/'opening/glyphs.json',ART/'manifest/letterpress/00B.json',ART/'manifest/letterpress/objects/00B.json.gz']
    need.extend(STUDIO/(name+'.comp') for name in ('highmist','shafts','steam','volume','liberty_steam','liberty_volume'))
    for k,shot in ORDER.items():
        f=k-LEAD
        if shot=='00':
            need.extend(ART/'opening/renders'/('Bell_%04d.%s'%(k+1,ext)) for ext in ('exr','json'))
            need.extend(ART/'opening/renders/relief'/('Die_%04d.%s'%(k+1,ext)) for ext in ('exr','json'))
        elif int(shot)<49:
            base=ART/'renders'/shot/('F%04d'%f)
            need.extend([base.with_suffix('.exr'),base.with_suffix('.json')])
    need.extend(scene_file(n) for n in MODELS)
    for start,last in ((264,395),(736,813),(1434,1459),(1460,1479),(1511,1575)):
        need.extend(ART/'renders/steam'/('S%04d.npz'%i) for i in range(start,last+1))
    for slot in range(4):
        r=range(1301,1365) if not slot else range(1365,1434)
        need.extend(ART/'renders/steam'/('T%d_%04d.npz'%(slot,i)) for i in r)
    need.extend(ART/'audio'/piece['file'] for piece in json.loads((ART/'audio/levels.json').read_text(encoding='utf-8-sig'))['tracks'].values())
    for p in (ART/'comps').glob('*.json'):json.loads(p.read_text(encoding='utf-8-sig'))
    # Third-party credit marks are optional. cards.ink uses text if they are absent.
    for n in MODELS:
        need.append(ART/'manifest'/(n+'.json'))
        need.append(ART/'manifest'/'objects'/(n+'.json.gz'))
    files=[f for f in need if not f.is_file() or not f.stat().st_size]
    if files:raise OSError('Missing or empty: '+', '.join(str(x) for x in files[:20]))
    for j in (0,1,2,41,45,46,47,48,49,50,51,52):
        n=f'{j:02d}';cue.baseline(n,CUT[n][0])
    print('CHECK OK',len(need),'required files,',len(MODELS)+1,'Blender projects,',FRAMES,'frames at 24 fps, 48 kHz stereo')
def render_stage(a):
    n=a.shot;lo,hi,_=CUT[n]
    first=a.first or 1;last=a.last or (first if a.first else hi-lo+1)
    if last<first:raise ValueError('End precedes start')
    i=locate(n,first);j=locate(n,last)
    if n=='00':
        folder=ART/'opening'
        if a.action=='meta':
            blend(scene_file(n),STUDIO/'bell_meta.py',folder/'renders',first,last)
        else:
            blend(scene_file(n),folder/'render_set.py',folder/'renders',100,88,f'{first}:{last}')
        blend(folder/'02_Letterpress.blend',folder/'strike.py',folder/'renders/relief',
              2560,56,f'{first}:{last}',*(['--meta'] if a.action=='meta' else []))
    else:
        script('bake',n,'--blender',BL,'--frames',f'{i-LEAD}:{j-LEAD}',*(['--meta'] if a.action=='meta' else []))
def main():
    ap=argparse.ArgumentParser(description=__doc__)
    spx=ap.add_subparsers(dest='action')
    for cmd in ['doctor','fullcheck','panel','audit','list','remix','checkfiles']:spx.add_parser(cmd)
    for cmd in ['bake','meta','build','flow','frame']:
        q=spx.add_parser(cmd)
        q.add_argument('shot',choices=ALL if cmd=='frame' else MODELS)
        if cmd in ['bake','meta']:
            q.add_argument('first',nargs='?',type=int,help='1-based local timeline')
            q.add_argument('last',nargs='?',type=int)
        if cmd=='frame':
            q.add_argument('local',type=int)
            q.add_argument('--out',type=Path)
    export=spx.add_parser('export')
    export.add_argument('--out',type=Path,default=DELIVER)
    export.add_argument('--replace',action='store_true')
    args=ap.parse_args()
    if args.action in ('panel',None):
        import panel
        panel.run()
    elif args.action=='doctor':source_check()
    elif args.action=='fullcheck':doctor()
    elif args.action=='checkfiles':
        from hashes import verify
        if not verify():raise SystemExit(1)
    elif args.action=='list':
        for n,(lo,hi,name) in CUT.items():print(n,lo,hi,hi-lo+1,name,' / '.join(registry.STAGES.get(n,[])))
    elif args.action=='frame':
        k=locate(args.shot,args.local)
        dst=args.out or ART/'delivery'/f'{args.shot}_{args.local:04d}_4K.png'
        target=ART/'opening/renders'/f'Bell_{k+1:04d}.exr' if args.shot=='00' else ART/'renders'/args.shot/f'F{k-LEAD:04d}.exr'
        if int(args.shot)<49 and not target.exists():
            raise SystemExit(f'Run bake {args.shot} {args.local} before this frame. See README.md for volume simulation.')
        still(k,dst);print(dst.resolve())
    elif args.action=='export':
        script('finish','--ffmpeg',FF,'--out',args.out,*(['--replace'] if args.replace else []))
    elif args.action=='audit':blend(None,STUDIO/'audit.py',ART/'manifest')
    elif args.action=='flow':smoke(args.shot)
    elif args.action in ('bake','meta'):render_stage(args)
    elif args.action=='remix':script('mixdown','--apply')
    elif args.action=='build':
        n=args.shot;archive(scene_file(n))
        if n=='00':
            archive(ART/'opening/02_Letterpress.blend')
            blend(None,ART/'opening/stage.py',ART/'opening/renders')
            blend(None,ART/'opening/dies.py')
        else:blend(None,STUDIO/'build.py',n)
        blend(None,STUDIO/'audit.py',ART/'manifest',n)
if __name__=='__main__':main()
